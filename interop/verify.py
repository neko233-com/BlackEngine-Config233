#!/usr/bin/env python3
"""Actual Wang fixture + independent Go/C# consumers. No update/download here."""
import argparse, hashlib, os, pathlib, re, subprocess, tempfile, shutil, tomllib

if not __debug__:
    raise SystemExit('qualification refuses Python optimized assertions')
root = pathlib.Path(__file__).resolve().parent.parent
p = argparse.ArgumentParser()
p.add_argument('--wang', type=pathlib.Path)
p.add_argument('--compiler-sha256')
p.add_argument('--reference-only', action='store_true')
a = p.parse_args()
assert a.reference_only != bool(a.wang), 'choose actual verified Wang or explicit reference-only'
expected = [root/'tests/fixtures/ItemConfig.client.expected.json', root/'tests/fixtures/ItemConfig.server.expected.json']
raw = root/'tests/fixtures/ItemConfig.tsv'
lock = (root/'wang.lock').read_bytes()
env = dict(os.environ, CWANG='0', DOTNET_CLI_TELEMETRY_OPTOUT='1', DOTNET_NOLOGO='1', GOPROXY='off', GOSUMDB='off', GOTOOLCHAIN='local')

def run(args, cwd=root):
    return subprocess.run([str(x) for x in args], cwd=cwd, env=env, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=90).stdout

with tempfile.TemporaryDirectory(prefix='config233-interop-') as d:
    work=pathlib.Path(d)
    if a.reference_only:
        assert not a.compiler_sha256
        print('REFERENCE-ONLY: no Wang execution')
        outputs=expected
    else:
        cli=a.wang.resolve(strict=True)
        assert re.fullmatch(r'[0-9a-f]{64}',a.compiler_sha256 or '')
        with cli.open("rb") as stream:
            assert hashlib.file_digest(stream, "sha256").hexdigest()==a.compiler_sha256
        sidecar=tomllib.loads((root/'wang-toolchain.toml').read_text())
        assert sidecar=={'schema':'wang-toolchain/1','wang':{'version':'1.0.11','tag':'v1.0.11'}}
        version=run([cli,'version']).decode().strip()
        assert re.fullmatch(r'wang 1\.0\.11',version), version
        # Installed v3 Git graph is an ordinary filesystem project, not an
        # arbitrary single-file build. Clone only the exact fixture inputs and
        # change the one entry declaration in owned scratch; no source checkout
        # mutation, dependency update or mixed path graph.
        project=work/'wang-project'; project.mkdir()
        manifest=(root/'wang.toml').read_bytes()
        parsed=tomllib.loads(manifest.decode())
        assert parsed['package']['entry']=='src/Config233.wang'
        before=b'entry = "src/Config233.wang"'
        after=b'entry = "tests/InteropFixture.wang"'
        assert manifest.count(before)==1
        adjusted=manifest.replace(before,after)
        parsed['package']['entry']='tests/InteropFixture.wang'
        assert tomllib.loads(adjusted.decode())==parsed
        (project/'wang.toml').write_bytes(adjusted)
        (project/'wang.lock').write_bytes(lock)
        shutil.copyfile(root/'wang-toolchain.toml',project/'wang-toolchain.toml')
        assert not any(path.is_symlink() for path in (root/'src').rglob('*'))
        shutil.copytree(root/'src',project/'src')
        (project/'tests/fixtures').mkdir(parents=True)
        shutil.copyfile(root/'tests/InteropFixture.wang',project/'tests/InteropFixture.wang')
        shutil.copyfile(raw,project/'tests/fixtures/ItemConfig.tsv')
        run([cli,'check','.','--ownership'],project)
        output=run([cli,'run','.'],project)
        assert (project/'wang.lock').read_bytes()==lock
        with cli.open("rb") as stream:
            assert hashlib.file_digest(stream,"sha256").hexdigest()==a.compiler_sha256
        assert len(output)<=8194, 'oversized emitted fixture'
        lines=output.splitlines()
        assert len(lines)==2, 'expected exactly two JSON records from Wang'
        outputs=[work/'client.json',work/'server.json']
        for file,line,ref in zip(outputs,lines,expected):
            assert line==ref.read_bytes().rstrip(b'\r\n'), 'exact wire differs from checked fixture'
            file.write_bytes(line+b'\n')
        print('ACTUAL WANG two-side emitted wire exact')
    go = work/'go-oracle'
    run(['go','build','-o',go,root/'interop/go/main.go'])
    print(run([go,raw,*outputs]).decode().strip())
    # Copy the project into private scratch, avoiding build artifacts in source.
    dotnet=work/'dotnet';shutil.copytree(root/'interop/dotnet',dotnet)
    run(['dotnet','restore','ConfigInterop.csproj','--configfile','NuGet.Config'],dotnet)
    run(['dotnet','build','ConfigInterop.csproj','--no-restore','-o',work/'dotnet-bin'],dotnet)
    cs=['dotnet',work/'dotnet-bin/ConfigInterop.dll']
    print(run([*cs,*outputs]).decode().strip())
    # Reuse the two compiled tiny consumers; no extra build per negative.
    client=outputs[0].read_bytes()
    variants={
        'server-leak':client.replace(b'"rate":',b'"secret":"SERVER_MARKER","rate":',1),
        'duplicate':client.replace(b'"name":',b'"id":9223372036854775807,"name":',1),
        'overflow':client.replace(b'9223372036854775807',b'9223372036854775808',1),
        'rounded':client.replace(b'0.10000000000000000001',b'0.1',1),
        'array':client.replace(b'[-9223372036854775808,9223372036854775807]',b'[0,9223372036854775807]',1),
    }
    for name, value in variants.items():
        assert value != client
        bad=work/(name+'.json');bad.write_bytes(value)
        for cmd in ([go,raw,bad,outputs[1]],[*cs,bad,outputs[1]]):
            result=subprocess.run([str(x) for x in cmd], cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10)
            assert result.returncode!=0, f'{name}: consumer accepted malformed projection'
    print('Go/C# malformed projection refusals: 10/10')
assert (root/'wang.lock').read_bytes()==lock, 'dependency lock mutated'
