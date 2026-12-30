// Independent consumer: derives the expected projection from the actual TSV
// with encoding/csv, and separately validates typed JSON numeric lanes.
package main

import (
	"bytes"
	"encoding/csv"
	"encoding/json"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"
)

type item struct {
	ID     int64       `json:"id"`
	Name   string      `json:"name"`
	Secret *string     `json:"secret,omitempty"`
	Rate   json.Number `json:"rate"`
	Tags   []string    `json:"tags"`
	IDs    []int64     `json:"ids"`
}

func require(ok bool, reason string) {
	if !ok {
		panic(reason)
	}
}
func readBounded(path string, max int64) []byte {
	f, err := os.Open(path)
	if err != nil {
		panic(err)
	}
	defer f.Close()
	b, err := io.ReadAll(io.LimitReader(f, max+1))
	if err != nil {
		panic(err)
	}
	require(int64(len(b)) <= max, "fixture exceeds bound")
	return b
}
func decodeExact(b []byte, target any) {
	d := json.NewDecoder(bytes.NewReader(b))
	d.DisallowUnknownFields()
	d.UseNumber()
	if err := d.Decode(target); err != nil {
		panic(err)
	}
	var extra any
	require(d.Decode(&extra) == io.EOF, "trailing JSON")
}
func expected(tsv []byte, server bool) item {
	r := csv.NewReader(bytes.NewReader(tsv))
	r.Comma = '\t'
	r.FieldsPerRecord = 7
	rows, err := r.ReadAll()
	if err != nil {
		panic(err)
	}
	require(len(rows) == 6, "expected exact five metadata plus one data record")
	side := 2
	if server {
		side = 4
	}
	require(rows[side][0] == map[bool]string{true: "SERVER", false: "CLIENT"}[server] && rows[3][0] == "TYPE", "bad metadata")
	want := map[string]string{"id": "long", "name": "string", "rate": "float32", "tags": "string[]", "ids": "int64[]"}
	if server {
		want["secret"] = "string"
	}
	values := map[string]string{}
	for i := 1; i < len(rows[side]); i++ {
		name := rows[side][i]
		if name == "" {
			continue
		}
		kind, ok := want[name]
		require(ok && kind == rows[3][i], "unexpected/incorrect selected column")
		_, dup := values[name]
		require(!dup, "duplicate column")
		values[name] = rows[5][i]
	}
	require(len(values) == len(want), "missing selected column")
	id, err := strconv.ParseInt(values["id"], 10, 64)
	if err != nil {
		panic(err)
	}
	v := item{ID: id, Name: values["name"], Rate: json.Number(values["rate"])}
	if server {
		secret := values["secret"]
		v.Secret = &secret
	}
	decodeExact([]byte(values["tags"]), &v.Tags)
	decodeExact([]byte(values["ids"]), &v.IDs)
	return v
}
func equal(a, b item) bool {
	if a.ID != b.ID || a.Name != b.Name || a.Rate.String() != b.Rate.String() || len(a.Tags) != len(b.Tags) || len(a.IDs) != len(b.IDs) || (a.Secret == nil) != (b.Secret == nil) {
		return false
	}
	if a.Secret != nil && *a.Secret != *b.Secret {
		return false
	}
	for i := range a.Tags {
		if a.Tags[i] != b.Tags[i] {
			return false
		}
	}
	for i := range a.IDs {
		if a.IDs[i] != b.IDs[i] {
			return false
		}
	}
	return true
}
func main() {
	require(len(os.Args) == 4, "usage: go run main.go fixture.tsv client.json server.json")
	tsv := readBounded(os.Args[1], 8192)
	for i := 0; i < 2; i++ {
		b := readBounded(os.Args[i+2], 4096)
		var got []item
		decodeExact(b, &got)
		require(len(got) == 1, "one row required")
		want := expected(tsv, i == 1)
		require(equal(got[0], want), "typed projection differs from independent TSV")
		// Require exact key membership and reject duplicate keys by re-emitting
		// canonical fixture order in this scoped wire (no HTML-sensitive input).
		canonical, err := json.Marshal([]item{want})
		if err != nil {
			panic(err)
		}
		require(bytes.Equal(bytes.TrimSuffix(b, []byte("\n")), canonical), "wire bytes or key membership differ")
		require(got[0].ID == 9223372036854775807 && got[0].IDs[0] == -9223372036854775808 && got[0].IDs[1] == 9223372036854775807, "signed 64-bit precision lost")
		require(got[0].Rate.String() == "0.10000000000000000001", "decimal spelling lost")
		if i == 0 {
			require(!strings.Contains(string(b), "SERVER_MARKER") && got[0].Secret == nil, "client leaked server secret")
		}
	}
	fmt.Println("Go exact TSV projection+typed JSON parity: 2/2")
}
