---
id: docs.generated.index
title: 生成索引
summary: 从 frontmatter 自动生成的导航；勿手改。
type: reference
kind: index
status: active
owner: "@platform"
source_type: doc
source: schema/taxonomy.json
last_reviewed: 2026-11-11
related: []
---

# 生成索引

> 生成文件，勿手改。运行 `python tools/repo-kit/generate.py --root . --write` 重建。

## 按 type

### reference

| 页面 | kind | status | owner | tier | source |
|---|---|---|---|---|---|
| [文档索引](../index.md) | index | active | @simiely | normal | `README.md` |
| [踩坑索引（按主题）](../pitfalls/index.md) | index | active | @platform | normal | `rules/关键坑.md` |
| [能力清单（走查步骤 1 产出）](../walkthrough/capabilities.md) | note | active | @simiely | normal | `docs/walkthrough/capabilities.md` |
| [走查素材剧本 + 覆盖矩阵（走查步骤 2 产出）](../walkthrough/scenarios.md) | note | active | @simiely | normal | `docs/walkthrough/scenarios.md` |

## Reports

| 页面 | status | owner | tier | source |
|---|---|---|---|---|
| [代码体检报告（死代码与模块化）· 第 1 轮](../walkthrough/audit-deadcode-r1.md) | resolved | @simiely | normal | `docs/walkthrough/audit-deadcode-r1.md` |
| [长远优化路线图（稳定性 / 高效性）](../walkthrough/optimization-roadmap.md) | active | @simiely | normal | `docs/walkthrough/optimization-roadmap.md` |
| [33 条链路走查报告（第 1 轮）](../walkthrough/report-r1.md) | resolved | @simiely | normal | `docs/walkthrough/report-r1.md` |
| [UI v2 真机走查报告（第 2 轮）](../walkthrough/report-r2.md) | resolved | @simiely | normal | `docs/walkthrough/report-r2.md` |

## Pitfalls

| 坑 | severity | 症状 | applies_to | status |
|---|---|---|---|---|
| [必须加 --python-exit-code 1，否则异常被吞成成功](../pitfalls/005-python-exit-code.md) | critical | 任务显示「全部完成」，输出目录却没有图；日志里只有一行被淹没的 Python traceback。 | `docs.walkthrough.capabilities` | active |
| [输出路径必须自己替换 ####，两边都不能交给 Blender](../pitfalls/009-output-path-hash-replacement.md) | critical | 渲染 6 帧只得到一个名为 f_####.png 的文件，或出现 f_00010001.png 这类奇怪文件名。 | `docs.walkthrough.capabilities` | active |
| [指定场景必须回读校验](../pitfalls/029-scene-activation-verify.md) | critical | 选错场景名后得到一整套错图，界面还报「全部完成」。 | `docs.walkthrough.capabilities` | active |
| [崩溃后接着渲要反向设计，不能靠崩溃时打标记](../pitfalls/032-crash-resume-reverse-design.md) | critical | 被杀后重启没有自动续跑，断点文件里没有任何崩溃标记。 | `docs.walkthrough.capabilities` | active |
| [上游算出来、下游没人接就是死字段](../pitfalls/056-dead-field-no-consumer.md) | critical | 用户拿到一整套错场景的图，且没有任何提示；433 条测试全绿。 | `docs.walkthrough.audit-deadcode-r1` | active |
| [新模块名不能撞标准库名](../pitfalls/060-module-name-stdlib-shadow.md) | critical | exe 双击没反应或 AttributeError: module has no attribute Queue；源码/单测正常。 | `docs.walkthrough.audit-deadcode-r1` | active |
| [影响出图内容的字段必须同步进任务签名](../pitfalls/061-task-signature-new-fields.md) | critical | 改了「集合显示」后继续渲染，已完成帧还是旧集合的图，没有任何报错。 | `docs.walkthrough.capabilities` | active |
| [demo/自检绝不能写用户真实存档，存档里的可执行路径不能无条件信任](../pitfalls/062-demo-must-not-touch-real-store.md) | critical | 读取工程配置/渲染时报 SyntaxError: Non-UTF-8 或 NameError: BLENDER；实际在跑 python.exe。 | `docs.walkthrough.capabilities` | active |
| [Blender 5.2 的进度输出格式与 4.x 完全不同](../pitfalls/001-blender-5-progress-format.md) | high | 进度条一直停在 0，ETA 显示「尚无样本」，但 Blender 实际在正常渲染并落盘。 | `docs.walkthrough.capabilities` | active |
| [驱动脚本的每个输出行都要 flush](../pitfalls/004-flush-stdout-lines.md) | high | Blender 已经在渲后续帧，界面日志与进度却停在第 1 帧，直到进程结束才一次性刷出。 | `docs.walkthrough.capabilities` | active |
| [tkinter sidecar 的 DLL 必须整包收](../pitfalls/008-tkinter-sidecar-dll-bundle.md) | high | 源码启动界面时报 DLL load failed（常见缺 zlib1.dll），或自举后仍找不到 _tkinter。 | `docs.walkthrough.capabilities` | active |
| [别拿 RenderSettings.engine 的 enum_items 当能力清单](../pitfalls/010-engine-enum-not-capability.md) | high | 界面把 CYCLES 判成不可用，只剩 EEVEE；或写 scene.engine 时静默 AttributeError。 | `docs.walkthrough.capabilities` | active |
| [单帧重试额度只能在收到该帧 frame_start 时 +1](../pitfalls/011-per-frame-retry-accounting.md) | high | 崩在第 3 帧后重启，第 4 帧及以后被标记为放弃，明明一次都没尝试过。 | `docs.walkthrough.capabilities` | active |
| [读 Blender stdout 要按 \r 切行](../pitfalls/012-stdout-split-on-cr.md) | high | 日志要到进程结束才出现，或整轮进度只有一条不断变长的行。 | `docs.walkthrough.capabilities` | active |
| [界面耗时操作一律后台线程 + 事件回主线程](../pitfalls/014-tkinter-background-thread-events.md) | high | 渲染几分钟后界面随机无响应/崩溃，没有稳定复现步骤。 | `docs.walkthrough.report-r2` | active |
| [main.py 必须先自举再 import gui](../pitfalls/015-bootstrap-before-gui-import.md) | high | 源码启动界面直接 ModuleNotFoundError: No module named 'tkinter'，sidecar 没被带上。 | `docs.walkthrough.capabilities` | active |
| [打包后 .py 源码不在磁盘上](../pitfalls/017-pyinstaller-source-not-on-disk.md) | high | 源码方式正常，打包后运行报文件不存在（读 driver.py 时）。 | `docs.walkthrough.capabilities` | active |
| [PyInstaller datas 的元组顺序是（源路径, 目标目录）](../pitfalls/018-pyinstaller-datas-order.md) | high | 打包无报错、TOC 里也有记录，运行时却找不到随包数据文件。 | `docs.walkthrough.capabilities` | active |
| [exe 里带 tkinter 要整棵 tcl 目录](../pitfalls/019-tkinter-tcl-tree.md) | high | 打包后启动界面失败，报 Tcl 初始化错误或 version conflict；源码方式正常。 | `docs.walkthrough.capabilities` | active |
| [ctypes 调 Win32 必须先设 argtypes](../pitfalls/021-ctypes-argtypes-win32.md) | high | 调用 GDI/窗口 API 时报 ArgumentError: OverflowError: int too long to convert，看起来像参数传错。 | `docs.walkthrough.capabilities` | active |
| [控制台符号要挑 cp936 编得出来的](../pitfalls/023-cp936-console-symbols.md) | high | 渲染失败时 CLI 直接崩在打印符号上，看不到真正的错误信息。 | `docs.walkthrough.capabilities` | active |
| [静默吞异常的地方必须留痕](../pitfalls/024-silent-exception-needs-trace.md) | high | 进程返回 1，日志为空，完全看不出失败原因。 | `docs.walkthrough.capabilities` | active |
| [// 是相对 .blend 目录，不是绝对路径](../pitfalls/030-double-slash-blend-relative.md) | high | 输出模板永远退化成「工程名_####」，多场景之间看不出区别。 | `docs.walkthrough.capabilities` | active |
| [存档要存能重建任务的全部东西，而不是 JobConfig](../pitfalls/033-archive-full-task-definition.md) | high | 开机续跑时 Blender 路径/分辨率/重试次数与原来不一致，任务行为悄悄变了。 | `docs.walkthrough.capabilities` | active |
| [开机自启只写 HKCU，且必须识别登记项指向别处](../pitfalls/034-autostart-hkcu-path-check.md) | high | 勾着「开机自动启动」，开机却没反应；注册表里是旧路径。 | `docs.walkthrough.capabilities` | active |
| [界面开关不通电是本项目最容易犯的 bug](../pitfalls/035-ui-switch-not-wired.md) | high | 某个勾选项怎么点都没效果；界面截图看不出异常，单测也全绿。 | `docs.walkthrough.report-r2` | active |
| [会被另一个进程/时刻使用的路径，一律在配置诞生时绝对化](../pitfalls/036-absolutize-paths-at-config-time.md) | high | 开机续跑后产物和 .render_state.json 漂到另一个目录，续跑找不到断点从头再来。 | `docs.walkthrough.capabilities` | active |
| [Run 项的数据值上限 260 个字符](../pitfalls/037-run-key-260-char-limit.md) | high | 自启开关显示已开启，重启后程序没有起来；注册表里确实有值。 | `docs.walkthrough.capabilities` | active |
| [失败与崩溃不能共用同一套自动重试策略](../pitfalls/038-failure-vs-crash-retry.md) | high | 场景没有相机这类注定失败的任务，每次开机都自动重跑一遍。 | `docs.walkthrough.capabilities` | active |
| [一直重启要把限次参数默认成不限，但不能删掉兜底](../pitfalls/039-unlimited-restart-defaults.md) | high | 选了「一直重复」，任务还是中途停止，报帧 exhausted 或 no-progress。 | `docs.walkthrough.report-r2` | active |
| [系统盘写满会让机器卡在登录，水位要单独设高](../pitfalls/040-system-drive-full-watermark.md) | high | 渲染过夜后机器卡在登录界面或用户配置文件加载失败。 | `docs.walkthrough.capabilities` | active |
| [测试替身与真实现的常量表会分叉，且分叉时全绿](../pitfalls/044-fake-vs-real-constant-drift.md) | high | 用户用 TIFF 时文件名莫名多个后缀；单测与打包自检全绿。 | `docs.walkthrough.audit-deadcode-r1` | active |
| [用户主动停止和真的失败必须分开记账](../pitfalls/057-cancel-vs-crash-accounting.md) | high | 续跑少渲一帧，末尾报「有帧一直失败 · 放弃 1」，但该帧从没真正跑完过。 | `docs.walkthrough.capabilities` | active |
| [一个结果载荷被多处解释，必须写下谁优先](../pitfalls/058-payload-priority-rule.md) | high | 图全渲完了，状态栏说已取消、通知说已取消、关机动作不执行。 | `docs.walkthrough.report-r2` | active |
| [输出格式的合法位数只能运行时实测，换格式会顺手改位数](../pitfalls/059-output-format-depth-runtime.md) | high | 选了 16 位却出 8 位图；PNG→EXR→PNG 后 PNG 变成 16 位。 | `docs.walkthrough.capabilities` | active |
| [frozen 下 import tkinter 之前必须先挂 _brc](../pitfalls/063-frozen-apply-env-before-tkinter.md) | high | 源码方式正常，exe 启动报 No module named 'tkinter'。 | `docs.walkthrough.capabilities` | active |
| [tkinter after 心跳里任何异常都会让界面永久假死](../pitfalls/065-tkinter-after-heartbeat-finally.md) | high | 日志/状态栏停在同一时刻，磁盘却持续产出；用户报「日志没输出」。 | `docs.walkthrough.report-r2` | active |
| [重读配置不能覆盖用户手选](../pitfalls/066-form-reload-preserve-edits.md) | high | 取消勾选某集合后再点「读取配置」，隐藏设置丢失，渲染时该隐藏的没隐藏。 | `docs.walkthrough.report-r2` | active |
| [换配置/存档目录时必须迁移旧用户数据](../pitfalls/068-config-dir-with-migration.md) | high | 升级后队列/断点全空，旧目录里文件还在。 | `docs.walkthrough.capabilities` | active |
| [windowed 打包后任何「打印异常」都等于人间蒸发](../pitfalls/071-windowed-crashlog-hooks.md) | high | 点按钮没反应；没有日志、没有弹窗，任务管理器里进程正常。 | `docs.walkthrough.capabilities` | active |
| [同一个方法定义两次，后一份静默覆盖前一份](../pitfalls/072-duplicate-method-override.md) | high | 切队列项时勾选框不更新，hidden_collections 被旧勾选覆盖，设置串项/丢失。 | `docs.walkthrough.audit-deadcode-r1` | active |
| [打包期间不许改源码，否则版本号会在同一个构建里读到两个值](../pitfalls/074-freeze-source-during-build.md) | high | exe 文件资源是旧版本、标题栏是新版本；自检「通过」但两者不一致。 | `docs.walkthrough.capabilities` | active |
| [新增配置字段必须同时改三处，漏掉 from_dict 就是续跑时参数悄悄变了](../pitfalls/076-new-config-field-three-places.md) | high | 重开程序后降噪设置没了；存档里其实有值，读回来是 None。 | `docs.walkthrough.capabilities` | active |
| [有 UI 有数据结构不等于功能接通，查开关变量有没有被置真](../pitfalls/077-ui-state-machine-wiring.md) | high | 渲染完的工程状态永远停在「待跑」，用户以为没渲过又读一遍配置。 | `docs.walkthrough.report-r2` | active |
| [耦合指标要按边集合读，不能只比计数大小](../pitfalls/043-coupling-read-edge-set.md) | low | 重构后指标降了 1，实际是去掉 cli、加上包根，依赖质量没改善。 | `docs.walkthrough.optimization-roadmap` | active |
| [clam 滚动条的粗细由 -arrowsize 决定](../pitfalls/054-clam-scrollbar-arrowsize.md) | low | 想调细滚动条找不到选项；调了 width 没反应。 | `docs.walkthrough.report-r2` | active |
| [文件太长不等于要拆分，先分清职责混乱还是历史兼容层](../pitfalls/070-file-length-not-split-signal.md) | low | 按行数硬拆成 mixin，改业务要改多处，反而破坏「业务只改一处」的约定。 | `docs.walkthrough.optimization-roadmap` | active |
| [Blender 自带的 Remaining 是帧内剩余，不是队列总剩余](../pitfalls/002-blender-remaining-not-total.md) | medium | 界面 ETA 只有几秒，实际还要几十分钟；越到后面偏差越明显。 | `docs.walkthrough.capabilities` | active |
| [首帧必须从 ETA 基线里剔除](../pitfalls/003-first-frame-eta-baseline.md) | medium | 刚开始渲染时 ETA 显示几十分钟，第二帧后突然掉到几分钟，用户以为估算坏了。 | `docs.walkthrough.capabilities` | active |
| [reg.exe 在黑名单里，不能用注册表探测 Blender](../pitfalls/006-reg-exe-blacklisted.md) | medium | 自动探测 Blender 安装位置时命令报错或没有任何输出，界面提示「未找到 Blender」。 | `docs.walkthrough.capabilities` | active |
| [本机 MSI 服务不可用，别依赖 .msi 安装路线](../pitfalls/007-msi-service-unavailable.md) | medium | 静默安装 Python/tcl 组件时返回 0x80070643，安装目录没有产物。 | `docs.walkthrough.capabilities` | active |
| [ttk 深色主题必须先切 clam](../pitfalls/013-ttk-clam-theme-first.md) | medium | 日志区变深了，输入框和下拉却仍是白色；配置代码看起来完全正常。 | `docs.walkthrough.report-r2` | active |
| [Blender 默认输出路径 /tmp 等于没设置](../pitfalls/016-blender-tmp-default-path.md) | medium | 读取配置后输出模板显示 /tmp 或空目录，点开始渲染报路径不存在/写到意外位置。 | `docs.walkthrough.capabilities` | active |
| [小图标不能靠等比缩放](../pitfalls/020-icon-scaling-per-size.md) | medium | 任务栏/资源管理器里的图标看不清图形，只剩一团色块；大图预览却正常。 | `docs.walkthrough.report-r2` | active |
| [exe 图标与 Tk 窗口图标是两回事](../pitfalls/022-exe-vs-window-icon.md) | medium | exe 文件图标正确，打开后窗口标题栏/任务栏还是 Tk 默认图标。 | `docs.walkthrough.report-r2` | active |
| [--windowed 的 exe 没有可用的 stderr](../pitfalls/025-windowed-no-stderr.md) | medium | 双击 exe 没反应，任务管理器里有进程；没有任何错误提示。 | `docs.walkthrough.capabilities` | active |
| [.bat 可以直接当 subprocess 的 args[0]](../pitfalls/026-bat-as-subprocess-target.md) | medium | 用 .bat 做「必崩启动器」时找不到路径（返回 1），或计数器多出 CR 导致判断失败。 | `docs.walkthrough.capabilities` | active |
| [跨进程的时序断言要能证伪](../pitfalls/027-cross-process-timing-assertions.md) | medium | 同一条冒烟用例有时通过有时失败，崩溃次数每次不同。 | `docs.walkthrough.capabilities` | active |
| [读 Win32 PE 资源前一律先绝对化路径](../pitfalls/028-win32-resource-absolute-path.md) | medium | exe 版本资源像没写进去；GetFileVersionInfoSizeW 返回 0 但不报错。 | `docs.walkthrough.capabilities` | active |
| [界面下拉别维护「显示值 / 实际值」两张表](../pitfalls/031-dropdown-single-source.md) | medium | 下拉框显示英文裸值，中文选项从未出现；另一张表成了死代码。 | `docs.walkthrough.report-r2` | active |
| [架构结论必须由脚本量出来，第一个数字一定要怀疑](../pitfalls/041-architecture-metrics-first-number.md) | medium | Ca/Ce/环的数字与代码直觉不符；改了解析器后前后数字不可比。 | `docs.walkthrough.optimization-roadmap` | active |
| [打桩验证必须断言打桩真的生效](../pitfalls/042-stub-verification-must-verify.md) | medium | 号称「已用打桩验证」的测试，实际被测代码从未被改坏。 | `docs.index` | active |
| [兜底类的文档承诺要对照实现验一遍，并连着下一个环节](../pitfalls/045-fallback-docstring-verify.md) | medium | 状态文件损坏时开机认领静默失效；windowed 版没有 stderr，连日志都没有。 | `docs.walkthrough.capabilities` | active |
| [方案选型先检索再定，第一个想法不等于方案](../pitfalls/046-research-before-solution.md) | medium | 自研锁文件在崩溃后留下残锁，PID 复用导致误判，或 check-then-create 竞态。 | `docs.walkthrough.capabilities` | active |
| [动态增删的行必须由一处集中重排，不能拿列表长度当网格行号](../pitfalls/047-tkinter-dynamic-grid-rows.md) | medium | 模型里有 3 段，界面只画得出段 1 和段 3；单测全绿。 | `docs.walkthrough.report-r2` | active |
| [wrap=none 的 Text + 只有竖向滚动条会静默裁掉长行](../pitfalls/048-text-wrap-none-clips.md) | medium | 日志里看不到完整错误行，横向也没有滚动条；复制出来却是完整的。 | `docs.walkthrough.report-r2` | active |
| [int(x or 1) 会把有意义的 0 当成没填](../pitfalls/049-int-or-default-zero.md) | medium | 用户写「每 5 帧」或 0（不限）却得到每帧都渲；界面与 CLI 行为不一致。 | `docs.walkthrough.capabilities` | active |
| [同一个展开规则必须收成一个原语，两条入口都调它](../pitfalls/050-single-expansion-primitive.md) | medium | CLI 渲的帧与界面显示的帧不一致；两边单测各自都绿。 | `docs.walkthrough.audit-deadcode-r1` | active |
| [Blender 5.x 的 Action 已经没有 fcurves](../pitfalls/051-blender-action-fcurves.md) | medium | 造测试场景时报 'Action' object has no attribute 'fcurves'，且异常被 Blender 吞掉只剩「文件不存在」。 | `docs.walkthrough.capabilities` | active |
| [ttk image 元素不持有 Python 对象，PhotoImage 被 GC 就画不出来](../pitfalls/052-ttk-image-gc.md) | medium | 界面上复选框凭空消失；reqwidth 量出来仍正常，日志无异常。 | `docs.walkthrough.report-r2` | active |
| [ttk 样式选项配了不生效也不报错](../pitfalls/053-ttk-style-options-silent.md) | medium | 改了选中颜色界面毫无变化；没有报错，代码看起来也合理。 | `docs.walkthrough.report-r2` | active |
| [重置一个对象只能有一份代码，手写清单一定会漏字段](../pitfalls/055-reset-single-source.md) | medium | 停止后再开始，状态栏整轮显示上一轮的取消状态与用时；单测全绿。 | `docs.walkthrough.report-r2` | active |
| [Cycles 的设备是两段信息，单读一段会显示空白](../pitfalls/064-cycles-device-two-parts.md) | medium | GPU 工程在设备下拉里显示空白；读配置看起来成功。 | `docs.walkthrough.capabilities` | active |
| [--ui=legacy 里的 legacy 指的是 v2 新界面](../pitfalls/067-ui-legacy-name-inverted.md) | medium | 按注释改 --ui=legacy，实际动到的是新界面；两个模式的行为与预期相反。 | `docs.walkthrough.report-r2` | active |
| [界面列表控件必须在启动时从存档回填一次](../pitfalls/069-list-backfill-on-start.md) | medium | 打开程序队列是空的；添加工程后旧项突然一起出现，像被自动加载。 | `docs.walkthrough.report-r2` | active |
| [废弃一套界面要连带清掉开关、标记、恒真分支、测试、依赖](../pitfalls/073-remove-ui-five-things.md) | medium | 删了旧界面仍有 --ui 参数；7 处 else 分支成死代码；requirements 还列着无人用的 Pillow。 | `docs.walkthrough.audit-deadcode-r1` | active |
| [读配置缓存不能只比 mtime，必须加 size 与工具路径](../pitfalls/075-inspect-cache-key.md) | medium | 工程内容已变，读配置仍返回旧引擎/采样；或换了 Blender 版本仍读上一版结果。 | `docs.walkthrough.capabilities` | active |

## 全部页面

| id | 标题 | type | kind | status |
|---|---|---|---|---|
| `docs.index` | [文档索引](../index.md) | reference | index | active |
| `docs.pitfalls.001-blender-5-progress-format` | [Blender 5.2 的进度输出格式与 4.x 完全不同](../pitfalls/001-blender-5-progress-format.md) | how-to | pitfall | active |
| `docs.pitfalls.002-blender-remaining-not-total` | [Blender 自带的 Remaining 是帧内剩余，不是队列总剩余](../pitfalls/002-blender-remaining-not-total.md) | how-to | pitfall | active |
| `docs.pitfalls.003-first-frame-eta-baseline` | [首帧必须从 ETA 基线里剔除](../pitfalls/003-first-frame-eta-baseline.md) | how-to | pitfall | active |
| `docs.pitfalls.004-flush-stdout-lines` | [驱动脚本的每个输出行都要 flush](../pitfalls/004-flush-stdout-lines.md) | how-to | pitfall | active |
| `docs.pitfalls.005-python-exit-code` | [必须加 --python-exit-code 1，否则异常被吞成成功](../pitfalls/005-python-exit-code.md) | how-to | pitfall | active |
| `docs.pitfalls.006-reg-exe-blacklisted` | [reg.exe 在黑名单里，不能用注册表探测 Blender](../pitfalls/006-reg-exe-blacklisted.md) | how-to | pitfall | active |
| `docs.pitfalls.007-msi-service-unavailable` | [本机 MSI 服务不可用，别依赖 .msi 安装路线](../pitfalls/007-msi-service-unavailable.md) | how-to | pitfall | active |
| `docs.pitfalls.008-tkinter-sidecar-dll-bundle` | [tkinter sidecar 的 DLL 必须整包收](../pitfalls/008-tkinter-sidecar-dll-bundle.md) | how-to | pitfall | active |
| `docs.pitfalls.009-output-path-hash-replacement` | [输出路径必须自己替换 ####，两边都不能交给 Blender](../pitfalls/009-output-path-hash-replacement.md) | how-to | pitfall | active |
| `docs.pitfalls.010-engine-enum-not-capability` | [别拿 RenderSettings.engine 的 enum_items 当能力清单](../pitfalls/010-engine-enum-not-capability.md) | how-to | pitfall | active |
| `docs.pitfalls.011-per-frame-retry-accounting` | [单帧重试额度只能在收到该帧 frame_start 时 +1](../pitfalls/011-per-frame-retry-accounting.md) | how-to | pitfall | active |
| `docs.pitfalls.012-stdout-split-on-cr` | [读 Blender stdout 要按 \r 切行](../pitfalls/012-stdout-split-on-cr.md) | how-to | pitfall | active |
| `docs.pitfalls.013-ttk-clam-theme-first` | [ttk 深色主题必须先切 clam](../pitfalls/013-ttk-clam-theme-first.md) | how-to | pitfall | active |
| `docs.pitfalls.014-tkinter-background-thread-events` | [界面耗时操作一律后台线程 + 事件回主线程](../pitfalls/014-tkinter-background-thread-events.md) | how-to | pitfall | active |
| `docs.pitfalls.015-bootstrap-before-gui-import` | [main.py 必须先自举再 import gui](../pitfalls/015-bootstrap-before-gui-import.md) | how-to | pitfall | active |
| `docs.pitfalls.016-blender-tmp-default-path` | [Blender 默认输出路径 /tmp 等于没设置](../pitfalls/016-blender-tmp-default-path.md) | how-to | pitfall | active |
| `docs.pitfalls.017-pyinstaller-source-not-on-disk` | [打包后 .py 源码不在磁盘上](../pitfalls/017-pyinstaller-source-not-on-disk.md) | how-to | pitfall | active |
| `docs.pitfalls.018-pyinstaller-datas-order` | [PyInstaller datas 的元组顺序是（源路径, 目标目录）](../pitfalls/018-pyinstaller-datas-order.md) | how-to | pitfall | active |
| `docs.pitfalls.019-tkinter-tcl-tree` | [exe 里带 tkinter 要整棵 tcl 目录](../pitfalls/019-tkinter-tcl-tree.md) | how-to | pitfall | active |
| `docs.pitfalls.020-icon-scaling-per-size` | [小图标不能靠等比缩放](../pitfalls/020-icon-scaling-per-size.md) | how-to | pitfall | active |
| `docs.pitfalls.021-ctypes-argtypes-win32` | [ctypes 调 Win32 必须先设 argtypes](../pitfalls/021-ctypes-argtypes-win32.md) | how-to | pitfall | active |
| `docs.pitfalls.022-exe-vs-window-icon` | [exe 图标与 Tk 窗口图标是两回事](../pitfalls/022-exe-vs-window-icon.md) | how-to | pitfall | active |
| `docs.pitfalls.023-cp936-console-symbols` | [控制台符号要挑 cp936 编得出来的](../pitfalls/023-cp936-console-symbols.md) | how-to | pitfall | active |
| `docs.pitfalls.024-silent-exception-needs-trace` | [静默吞异常的地方必须留痕](../pitfalls/024-silent-exception-needs-trace.md) | how-to | pitfall | active |
| `docs.pitfalls.025-windowed-no-stderr` | [--windowed 的 exe 没有可用的 stderr](../pitfalls/025-windowed-no-stderr.md) | how-to | pitfall | active |
| `docs.pitfalls.026-bat-as-subprocess-target` | [.bat 可以直接当 subprocess 的 args[0]](../pitfalls/026-bat-as-subprocess-target.md) | how-to | pitfall | active |
| `docs.pitfalls.027-cross-process-timing-assertions` | [跨进程的时序断言要能证伪](../pitfalls/027-cross-process-timing-assertions.md) | how-to | pitfall | active |
| `docs.pitfalls.028-win32-resource-absolute-path` | [读 Win32 PE 资源前一律先绝对化路径](../pitfalls/028-win32-resource-absolute-path.md) | how-to | pitfall | active |
| `docs.pitfalls.029-scene-activation-verify` | [指定场景必须回读校验](../pitfalls/029-scene-activation-verify.md) | how-to | pitfall | active |
| `docs.pitfalls.030-double-slash-blend-relative` | [// 是相对 .blend 目录，不是绝对路径](../pitfalls/030-double-slash-blend-relative.md) | how-to | pitfall | active |
| `docs.pitfalls.031-dropdown-single-source` | [界面下拉别维护「显示值 / 实际值」两张表](../pitfalls/031-dropdown-single-source.md) | how-to | pitfall | active |
| `docs.pitfalls.032-crash-resume-reverse-design` | [崩溃后接着渲要反向设计，不能靠崩溃时打标记](../pitfalls/032-crash-resume-reverse-design.md) | how-to | pitfall | active |
| `docs.pitfalls.033-archive-full-task-definition` | [存档要存能重建任务的全部东西，而不是 JobConfig](../pitfalls/033-archive-full-task-definition.md) | how-to | pitfall | active |
| `docs.pitfalls.034-autostart-hkcu-path-check` | [开机自启只写 HKCU，且必须识别登记项指向别处](../pitfalls/034-autostart-hkcu-path-check.md) | how-to | pitfall | active |
| `docs.pitfalls.035-ui-switch-not-wired` | [界面开关不通电是本项目最容易犯的 bug](../pitfalls/035-ui-switch-not-wired.md) | how-to | pitfall | active |
| `docs.pitfalls.036-absolutize-paths-at-config-time` | [会被另一个进程/时刻使用的路径，一律在配置诞生时绝对化](../pitfalls/036-absolutize-paths-at-config-time.md) | how-to | pitfall | active |
| `docs.pitfalls.037-run-key-260-char-limit` | [Run 项的数据值上限 260 个字符](../pitfalls/037-run-key-260-char-limit.md) | how-to | pitfall | active |
| `docs.pitfalls.038-failure-vs-crash-retry` | [失败与崩溃不能共用同一套自动重试策略](../pitfalls/038-failure-vs-crash-retry.md) | how-to | pitfall | active |
| `docs.pitfalls.039-unlimited-restart-defaults` | [一直重启要把限次参数默认成不限，但不能删掉兜底](../pitfalls/039-unlimited-restart-defaults.md) | how-to | pitfall | active |
| `docs.pitfalls.040-system-drive-full-watermark` | [系统盘写满会让机器卡在登录，水位要单独设高](../pitfalls/040-system-drive-full-watermark.md) | how-to | pitfall | active |
| `docs.pitfalls.041-architecture-metrics-first-number` | [架构结论必须由脚本量出来，第一个数字一定要怀疑](../pitfalls/041-architecture-metrics-first-number.md) | how-to | pitfall | active |
| `docs.pitfalls.042-stub-verification-must-verify` | [打桩验证必须断言打桩真的生效](../pitfalls/042-stub-verification-must-verify.md) | how-to | pitfall | active |
| `docs.pitfalls.043-coupling-read-edge-set` | [耦合指标要按边集合读，不能只比计数大小](../pitfalls/043-coupling-read-edge-set.md) | how-to | pitfall | active |
| `docs.pitfalls.044-fake-vs-real-constant-drift` | [测试替身与真实现的常量表会分叉，且分叉时全绿](../pitfalls/044-fake-vs-real-constant-drift.md) | how-to | pitfall | active |
| `docs.pitfalls.045-fallback-docstring-verify` | [兜底类的文档承诺要对照实现验一遍，并连着下一个环节](../pitfalls/045-fallback-docstring-verify.md) | how-to | pitfall | active |
| `docs.pitfalls.046-research-before-solution` | [方案选型先检索再定，第一个想法不等于方案](../pitfalls/046-research-before-solution.md) | how-to | pitfall | active |
| `docs.pitfalls.047-tkinter-dynamic-grid-rows` | [动态增删的行必须由一处集中重排，不能拿列表长度当网格行号](../pitfalls/047-tkinter-dynamic-grid-rows.md) | how-to | pitfall | active |
| `docs.pitfalls.048-text-wrap-none-clips` | [wrap=none 的 Text + 只有竖向滚动条会静默裁掉长行](../pitfalls/048-text-wrap-none-clips.md) | how-to | pitfall | active |
| `docs.pitfalls.049-int-or-default-zero` | [int(x or 1) 会把有意义的 0 当成没填](../pitfalls/049-int-or-default-zero.md) | how-to | pitfall | active |
| `docs.pitfalls.050-single-expansion-primitive` | [同一个展开规则必须收成一个原语，两条入口都调它](../pitfalls/050-single-expansion-primitive.md) | how-to | pitfall | active |
| `docs.pitfalls.051-blender-action-fcurves` | [Blender 5.x 的 Action 已经没有 fcurves](../pitfalls/051-blender-action-fcurves.md) | how-to | pitfall | active |
| `docs.pitfalls.052-ttk-image-gc` | [ttk image 元素不持有 Python 对象，PhotoImage 被 GC 就画不出来](../pitfalls/052-ttk-image-gc.md) | how-to | pitfall | active |
| `docs.pitfalls.053-ttk-style-options-silent` | [ttk 样式选项配了不生效也不报错](../pitfalls/053-ttk-style-options-silent.md) | how-to | pitfall | active |
| `docs.pitfalls.054-clam-scrollbar-arrowsize` | [clam 滚动条的粗细由 -arrowsize 决定](../pitfalls/054-clam-scrollbar-arrowsize.md) | how-to | pitfall | active |
| `docs.pitfalls.055-reset-single-source` | [重置一个对象只能有一份代码，手写清单一定会漏字段](../pitfalls/055-reset-single-source.md) | how-to | pitfall | active |
| `docs.pitfalls.056-dead-field-no-consumer` | [上游算出来、下游没人接就是死字段](../pitfalls/056-dead-field-no-consumer.md) | how-to | pitfall | active |
| `docs.pitfalls.057-cancel-vs-crash-accounting` | [用户主动停止和真的失败必须分开记账](../pitfalls/057-cancel-vs-crash-accounting.md) | how-to | pitfall | active |
| `docs.pitfalls.058-payload-priority-rule` | [一个结果载荷被多处解释，必须写下谁优先](../pitfalls/058-payload-priority-rule.md) | how-to | pitfall | active |
| `docs.pitfalls.059-output-format-depth-runtime` | [输出格式的合法位数只能运行时实测，换格式会顺手改位数](../pitfalls/059-output-format-depth-runtime.md) | how-to | pitfall | active |
| `docs.pitfalls.060-module-name-stdlib-shadow` | [新模块名不能撞标准库名](../pitfalls/060-module-name-stdlib-shadow.md) | how-to | pitfall | active |
| `docs.pitfalls.061-task-signature-new-fields` | [影响出图内容的字段必须同步进任务签名](../pitfalls/061-task-signature-new-fields.md) | how-to | pitfall | active |
| `docs.pitfalls.062-demo-must-not-touch-real-store` | [demo/自检绝不能写用户真实存档，存档里的可执行路径不能无条件信任](../pitfalls/062-demo-must-not-touch-real-store.md) | how-to | pitfall | active |
| `docs.pitfalls.063-frozen-apply-env-before-tkinter` | [frozen 下 import tkinter 之前必须先挂 _brc](../pitfalls/063-frozen-apply-env-before-tkinter.md) | how-to | pitfall | active |
| `docs.pitfalls.064-cycles-device-two-parts` | [Cycles 的设备是两段信息，单读一段会显示空白](../pitfalls/064-cycles-device-two-parts.md) | how-to | pitfall | active |
| `docs.pitfalls.065-tkinter-after-heartbeat-finally` | [tkinter after 心跳里任何异常都会让界面永久假死](../pitfalls/065-tkinter-after-heartbeat-finally.md) | how-to | pitfall | active |
| `docs.pitfalls.066-form-reload-preserve-edits` | [重读配置不能覆盖用户手选](../pitfalls/066-form-reload-preserve-edits.md) | how-to | pitfall | active |
| `docs.pitfalls.067-ui-legacy-name-inverted` | [--ui=legacy 里的 legacy 指的是 v2 新界面](../pitfalls/067-ui-legacy-name-inverted.md) | how-to | pitfall | active |
| `docs.pitfalls.068-config-dir-with-migration` | [换配置/存档目录时必须迁移旧用户数据](../pitfalls/068-config-dir-with-migration.md) | how-to | pitfall | active |
| `docs.pitfalls.069-list-backfill-on-start` | [界面列表控件必须在启动时从存档回填一次](../pitfalls/069-list-backfill-on-start.md) | how-to | pitfall | active |
| `docs.pitfalls.070-file-length-not-split-signal` | [文件太长不等于要拆分，先分清职责混乱还是历史兼容层](../pitfalls/070-file-length-not-split-signal.md) | how-to | pitfall | active |
| `docs.pitfalls.071-windowed-crashlog-hooks` | [windowed 打包后任何「打印异常」都等于人间蒸发](../pitfalls/071-windowed-crashlog-hooks.md) | how-to | pitfall | active |
| `docs.pitfalls.072-duplicate-method-override` | [同一个方法定义两次，后一份静默覆盖前一份](../pitfalls/072-duplicate-method-override.md) | how-to | pitfall | active |
| `docs.pitfalls.073-remove-ui-five-things` | [废弃一套界面要连带清掉开关、标记、恒真分支、测试、依赖](../pitfalls/073-remove-ui-five-things.md) | how-to | pitfall | active |
| `docs.pitfalls.074-freeze-source-during-build` | [打包期间不许改源码，否则版本号会在同一个构建里读到两个值](../pitfalls/074-freeze-source-during-build.md) | how-to | pitfall | active |
| `docs.pitfalls.075-inspect-cache-key` | [读配置缓存不能只比 mtime，必须加 size 与工具路径](../pitfalls/075-inspect-cache-key.md) | how-to | pitfall | active |
| `docs.pitfalls.076-new-config-field-three-places` | [新增配置字段必须同时改三处，漏掉 from_dict 就是续跑时参数悄悄变了](../pitfalls/076-new-config-field-three-places.md) | how-to | pitfall | active |
| `docs.pitfalls.077-ui-state-machine-wiring` | [有 UI 有数据结构不等于功能接通，查开关变量有没有被置真](../pitfalls/077-ui-state-machine-wiring.md) | how-to | pitfall | active |
| `docs.pitfalls.index` | [踩坑索引（按主题）](../pitfalls/index.md) | reference | index | active |
| `docs.walkthrough.audit-deadcode-r1` | [代码体检报告（死代码与模块化）· 第 1 轮](../walkthrough/audit-deadcode-r1.md) | reference | report | resolved |
| `docs.walkthrough.capabilities` | [能力清单（走查步骤 1 产出）](../walkthrough/capabilities.md) | reference | note | active |
| `docs.walkthrough.optimization-roadmap` | [长远优化路线图（稳定性 / 高效性）](../walkthrough/optimization-roadmap.md) | reference | report | active |
| `docs.walkthrough.report-r1` | [33 条链路走查报告（第 1 轮）](../walkthrough/report-r1.md) | reference | report | resolved |
| `docs.walkthrough.report-r2` | [UI v2 真机走查报告（第 2 轮）](../walkthrough/report-r2.md) | reference | report | resolved |
| `docs.walkthrough.scenarios` | [走查素材剧本 + 覆盖矩阵（走查步骤 2 产出）](../walkthrough/scenarios.md) | reference | note | active |
