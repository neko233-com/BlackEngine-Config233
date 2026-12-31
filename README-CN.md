# BlackEngine-Config233

独立的 Wang 游戏配表编译与运行时模块（MIT）。当前为 V0.2 开发源候选，针对已发布 Wang 1.1.0 做独立验收；历史 1.0.11 工具链 sidecar 暂不改动，尚未正式发布或验证其他平台。

- 保留 Config233 五行表头：注释、人类字段、CLIENT、TYPE、SERVER，第六行数据，第一列标识跳过。
- 客户端和服务端分别导出；同一明确 `id` 列，唯一主键，不依赖 map 遍历顺序；客户端产物不含 SERVER-only 字段和值。
- 严格支持 string、json 文本、bool、int32、int64、float32/64（有限宽度验证、保留原始十进制字面量），一维 JSON 数组（不猜测逗号或嵌套数组）；精确长整型边界，不经 float64 转换。严格拒绝缺列、重复字段和 ID、超预算。
- V0.2 源码迁移候选：旧 `Prepare/Commit` 借用快照与表引用逃逸不满足 Wang 1.1.0 严格所有权。新 `Database` 串行拥有表注册表及双 scalar 索引世代；`BeginPrepare/StageSheet/StageTsv/StageExisting/SealPrepared/CommitPrepared/AbortPrepared` 提供完整世代事务，未改动的表精确复用，不复制行数组；失效或失败不改变已提交世代。显式资源预算、每个标量行/数组元素引用均检查，重复计数、空数组零检查、同一投影同类型 ID，不做隐式转换。保留纯 Compile/Read/Export 以及已有 ReadActive 系列接口。详情见 [迁移指南](docs/MIGRATION-V0.2.md)，当前选定产品验收已通过：官方 Wang 1.1.0 Linux x64 原生云环境（非 Kiri）、CWANG=0、空 PATH、单 worker，strict 210 函数/6 模块/0 诊断；新增三项及两项迁移用例 Source/WBC/native 各 5 次，共 15 次通过，无失败/跳过/不支持。9 个精确文件（72,015 字节），Csv 原锁定提交临时本地路径，临时目录清理。旧 baseline 语法及借用错误仍保留为历史证据；独立架构见证与产品测试分开。不代表旧全量/独立安装/XLSX/跨语言/其他平台。无跨线程无锁、老 reader 租约或堆内存/性能承诺。
- 引号 TSV 已提供原始五行解析与独立投影，使用精确锁定 wang-csv；XLSX 独立作者侧源码候选见 [authoring/xlsx](authoring/xlsx/README-CN.md)，正式编译和独立验证待运行；待补全：显式浮点二进制转换、类型代码生成、可空跨表引用、增量构建和独立消费者验证。没有借用私有项目配表，未核实 tuanjie-project-sf 的实际兼容性。

所需官方 Wang 工具链见同目录 wang-toolchain.toml（1.0.11/v1.0.11），由外部资格验证
执行，不宣称编译器清单已原生强制、不预填尚未发布的校验和。
