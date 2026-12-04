---
id: docs.generated.pitfalls
title: 踩坑索引
summary: 从 kind=pitfall 页面自动生成的失败模式索引；勿手改。
type: reference
kind: index
status: active
owner: "@platform"
source_type: doc
source: schema/taxonomy.json
last_reviewed: 2026-11-11
related: []
---

# 踩坑索引

> 生成文件，勿手改。运行 `python tools/repo-kit/generate.py --root . --write` 重建。
> 每个坑的权威内容在它自己的页面；本页只做导航。

## 未解决（77）

| 严重度 | 坑 | 症状 | scope | 曝光/采纳/事故 | status |
|---|---|---|---|---|---|
| critical | [必须加 --python-exit-code 1，否则异常被吞成成功](../pitfalls/005-python-exit-code.md) | 任务显示「全部完成」，输出目录却没有图；日志里只有一行被淹没的 Python traceback。 | `version:5.2` | 0/0/0 | active |
| critical | [输出路径必须自己替换 ####，两边都不能交给 Blender](../pitfalls/009-output-path-hash-replacement.md) | 渲染 6 帧只得到一个名为 f_####.png 的文件，或出现 f_00010001.png 这类奇怪文件名。 | `version:5.2` | 0/0/0 | active |
| critical | [指定场景必须回读校验](../pitfalls/029-scene-activation-verify.md) | 选错场景名后得到一整套错图，界面还报「全部完成」。 | `version:5.2` | 0/0/0 | active |
| critical | [崩溃后接着渲要反向设计，不能靠崩溃时打标记](../pitfalls/032-crash-resume-reverse-design.md) | 被杀后重启没有自动续跑，断点文件里没有任何崩溃标记。 | `project:blender-render-console` | 0/0/0 | active |
| critical | [上游算出来、下游没人接就是死字段](../pitfalls/056-dead-field-no-consumer.md) | 用户拿到一整套错场景的图，且没有任何提示；433 条测试全绿。 | `project:blender-render-console` | 0/0/0 | active |
| critical | [新模块名不能撞标准库名](../pitfalls/060-module-name-stdlib-shadow.md) | exe 双击没反应或 AttributeError: module has no attribute Queue；源码/单测正常。 | `project:blender-render-console` | 0/0/0 | active |
| critical | [影响出图内容的字段必须同步进任务签名](../pitfalls/061-task-signature-new-fields.md) | 改了「集合显示」后继续渲染，已完成帧还是旧集合的图，没有任何报错。 | `project:blender-render-console` | 0/0/0 | active |
| critical | [demo/自检绝不能写用户真实存档，存档里的可执行路径不能无条件信任](../pitfalls/062-demo-must-not-touch-real-store.md) | 读取工程配置/渲染时报 SyntaxError: Non-UTF-8 或 NameError: BLENDER；实际在跑 python.exe。 | `project:blender-render-console` | 0/0/0 | active |
| high | [Blender 5.2 的进度输出格式与 4.x 完全不同](../pitfalls/001-blender-5-progress-format.md) | 进度条一直停在 0，ETA 显示「尚无样本」，但 Blender 实际在正常渲染并落盘。 | `version:5.2` | 0/0/0 | active |
| high | [驱动脚本的每个输出行都要 flush](../pitfalls/004-flush-stdout-lines.md) | Blender 已经在渲后续帧，界面日志与进度却停在第 1 帧，直到进程结束才一次性刷出。 | `project:blender-render-console` | 0/0/0 | active |
| high | [tkinter sidecar 的 DLL 必须整包收](../pitfalls/008-tkinter-sidecar-dll-bundle.md) | 源码启动界面时报 DLL load failed（常见缺 zlib1.dll），或自举后仍找不到 _tkinter。 | `project:blender-render-console` | 0/0/0 | active |
| high | [别拿 RenderSettings.engine 的 enum_items 当能力清单](../pitfalls/010-engine-enum-not-capability.md) | 界面把 CYCLES 判成不可用，只剩 EEVEE；或写 scene.engine 时静默 AttributeError。 | `version:5.2` | 0/0/0 | active |
| high | [单帧重试额度只能在收到该帧 frame_start 时 +1](../pitfalls/011-per-frame-retry-accounting.md) | 崩在第 3 帧后重启，第 4 帧及以后被标记为放弃，明明一次都没尝试过。 | `project:blender-render-console` | 0/0/0 | active |
| high | [读 Blender stdout 要按 \r 切行](../pitfalls/012-stdout-split-on-cr.md) | 日志要到进程结束才出现，或整轮进度只有一条不断变长的行。 | `project:blender-render-console` | 0/0/0 | active |
| high | [界面耗时操作一律后台线程 + 事件回主线程](../pitfalls/014-tkinter-background-thread-events.md) | 渲染几分钟后界面随机无响应/崩溃，没有稳定复现步骤。 | `general` | 0/0/0 | active |
| high | [main.py 必须先自举再 import gui](../pitfalls/015-bootstrap-before-gui-import.md) | 源码启动界面直接 ModuleNotFoundError: No module named 'tkinter'，sidecar 没被带上。 | `project:blender-render-console` | 0/0/0 | active |
| high | [打包后 .py 源码不在磁盘上](../pitfalls/017-pyinstaller-source-not-on-disk.md) | 源码方式正常，打包后运行报文件不存在（读 driver.py 时）。 | `general` | 0/0/0 | active |
| high | [PyInstaller datas 的元组顺序是（源路径, 目标目录）](../pitfalls/018-pyinstaller-datas-order.md) | 打包无报错、TOC 里也有记录，运行时却找不到随包数据文件。 | `general` | 0/0/0 | active |
| high | [exe 里带 tkinter 要整棵 tcl 目录](../pitfalls/019-tkinter-tcl-tree.md) | 打包后启动界面失败，报 Tcl 初始化错误或 version conflict；源码方式正常。 | `general` | 0/0/0 | active |
| high | [ctypes 调 Win32 必须先设 argtypes](../pitfalls/021-ctypes-argtypes-win32.md) | 调用 GDI/窗口 API 时报 ArgumentError: OverflowError: int too long to convert，看起来像参数传错。 | `general` | 0/0/0 | active |
| high | [控制台符号要挑 cp936 编得出来的](../pitfalls/023-cp936-console-symbols.md) | 渲染失败时 CLI 直接崩在打印符号上，看不到真正的错误信息。 | `general` | 0/0/0 | active |
| high | [静默吞异常的地方必须留痕](../pitfalls/024-silent-exception-needs-trace.md) | 进程返回 1，日志为空，完全看不出失败原因。 | `project:blender-render-console` | 0/0/0 | active |
| high | [// 是相对 .blend 目录，不是绝对路径](../pitfalls/030-double-slash-blend-relative.md) | 输出模板永远退化成「工程名_####」，多场景之间看不出区别。 | `version:5.2` | 0/0/0 | active |
| high | [存档要存能重建任务的全部东西，而不是 JobConfig](../pitfalls/033-archive-full-task-definition.md) | 开机续跑时 Blender 路径/分辨率/重试次数与原来不一致，任务行为悄悄变了。 | `project:blender-render-console` | 0/0/0 | active |
| high | [开机自启只写 HKCU，且必须识别登记项指向别处](../pitfalls/034-autostart-hkcu-path-check.md) | 勾着「开机自动启动」，开机却没反应；注册表里是旧路径。 | `general` | 0/0/0 | active |
| high | [界面开关不通电是本项目最容易犯的 bug](../pitfalls/035-ui-switch-not-wired.md) | 某个勾选项怎么点都没效果；界面截图看不出异常，单测也全绿。 | `project:blender-render-console` | 0/0/0 | active |
| high | [会被另一个进程/时刻使用的路径，一律在配置诞生时绝对化](../pitfalls/036-absolutize-paths-at-config-time.md) | 开机续跑后产物和 .render_state.json 漂到另一个目录，续跑找不到断点从头再来。 | `project:blender-render-console` | 0/0/0 | active |
| high | [Run 项的数据值上限 260 个字符](../pitfalls/037-run-key-260-char-limit.md) | 自启开关显示已开启，重启后程序没有起来；注册表里确实有值。 | `general` | 0/0/0 | active |
| high | [失败与崩溃不能共用同一套自动重试策略](../pitfalls/038-failure-vs-crash-retry.md) | 场景没有相机这类注定失败的任务，每次开机都自动重跑一遍。 | `project:blender-render-console` | 0/0/0 | active |
| high | [一直重启要把限次参数默认成不限，但不能删掉兜底](../pitfalls/039-unlimited-restart-defaults.md) | 选了「一直重复」，任务还是中途停止，报帧 exhausted 或 no-progress。 | `project:blender-render-console` | 0/0/0 | active |
| high | [系统盘写满会让机器卡在登录，水位要单独设高](../pitfalls/040-system-drive-full-watermark.md) | 渲染过夜后机器卡在登录界面或用户配置文件加载失败。 | `general` | 0/0/0 | active |
| high | [测试替身与真实现的常量表会分叉，且分叉时全绿](../pitfalls/044-fake-vs-real-constant-drift.md) | 用户用 TIFF 时文件名莫名多个后缀；单测与打包自检全绿。 | `project:blender-render-console` | 0/0/0 | active |
| high | [用户主动停止和真的失败必须分开记账](../pitfalls/057-cancel-vs-crash-accounting.md) | 续跑少渲一帧，末尾报「有帧一直失败 · 放弃 1」，但该帧从没真正跑完过。 | `project:blender-render-console` | 0/0/0 | active |
| high | [一个结果载荷被多处解释，必须写下谁优先](../pitfalls/058-payload-priority-rule.md) | 图全渲完了，状态栏说已取消、通知说已取消、关机动作不执行。 | `project:blender-render-console` | 0/0/0 | active |
| high | [输出格式的合法位数只能运行时实测，换格式会顺手改位数](../pitfalls/059-output-format-depth-runtime.md) | 选了 16 位却出 8 位图；PNG→EXR→PNG 后 PNG 变成 16 位。 | `version:5.2` | 0/0/0 | active |
| high | [frozen 下 import tkinter 之前必须先挂 _brc](../pitfalls/063-frozen-apply-env-before-tkinter.md) | 源码方式正常，exe 启动报 No module named 'tkinter'。 | `general` | 0/0/0 | active |
| high | [tkinter after 心跳里任何异常都会让界面永久假死](../pitfalls/065-tkinter-after-heartbeat-finally.md) | 日志/状态栏停在同一时刻，磁盘却持续产出；用户报「日志没输出」。 | `general` | 0/0/0 | active |
| high | [重读配置不能覆盖用户手选](../pitfalls/066-form-reload-preserve-edits.md) | 取消勾选某集合后再点「读取配置」，隐藏设置丢失，渲染时该隐藏的没隐藏。 | `project:blender-render-console` | 0/0/0 | active |
| high | [换配置/存档目录时必须迁移旧用户数据](../pitfalls/068-config-dir-with-migration.md) | 升级后队列/断点全空，旧目录里文件还在。 | `project:blender-render-console` | 0/0/0 | active |
| high | [windowed 打包后任何「打印异常」都等于人间蒸发](../pitfalls/071-windowed-crashlog-hooks.md) | 点按钮没反应；没有日志、没有弹窗，任务管理器里进程正常。 | `general` | 0/0/0 | active |
| high | [同一个方法定义两次，后一份静默覆盖前一份](../pitfalls/072-duplicate-method-override.md) | 切队列项时勾选框不更新，hidden_collections 被旧勾选覆盖，设置串项/丢失。 | `project:blender-render-console` | 0/0/0 | active |
| high | [打包期间不许改源码，否则版本号会在同一个构建里读到两个值](../pitfalls/074-freeze-source-during-build.md) | exe 文件资源是旧版本、标题栏是新版本；自检「通过」但两者不一致。 | `project:blender-render-console` | 0/0/0 | active |
| high | [新增配置字段必须同时改三处，漏掉 from_dict 就是续跑时参数悄悄变了](../pitfalls/076-new-config-field-three-places.md) | 重开程序后降噪设置没了；存档里其实有值，读回来是 None。 | `project:blender-render-console` | 0/0/0 | active |
| high | [有 UI 有数据结构不等于功能接通，查开关变量有没有被置真](../pitfalls/077-ui-state-machine-wiring.md) | 渲染完的工程状态永远停在「待跑」，用户以为没渲过又读一遍配置。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [Blender 自带的 Remaining 是帧内剩余，不是队列总剩余](../pitfalls/002-blender-remaining-not-total.md) | 界面 ETA 只有几秒，实际还要几十分钟；越到后面偏差越明显。 | `version:5.2` | 0/0/0 | active |
| medium | [首帧必须从 ETA 基线里剔除](../pitfalls/003-first-frame-eta-baseline.md) | 刚开始渲染时 ETA 显示几十分钟，第二帧后突然掉到几分钟，用户以为估算坏了。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [reg.exe 在黑名单里，不能用注册表探测 Blender](../pitfalls/006-reg-exe-blacklisted.md) | 自动探测 Blender 安装位置时命令报错或没有任何输出，界面提示「未找到 Blender」。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [本机 MSI 服务不可用，别依赖 .msi 安装路线](../pitfalls/007-msi-service-unavailable.md) | 静默安装 Python/tcl 组件时返回 0x80070643，安装目录没有产物。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [ttk 深色主题必须先切 clam](../pitfalls/013-ttk-clam-theme-first.md) | 日志区变深了，输入框和下拉却仍是白色；配置代码看起来完全正常。 | `general` | 0/0/0 | active |
| medium | [Blender 默认输出路径 /tmp 等于没设置](../pitfalls/016-blender-tmp-default-path.md) | 读取配置后输出模板显示 /tmp 或空目录，点开始渲染报路径不存在/写到意外位置。 | `version:5.2` | 0/0/0 | active |
| medium | [小图标不能靠等比缩放](../pitfalls/020-icon-scaling-per-size.md) | 任务栏/资源管理器里的图标看不清图形，只剩一团色块；大图预览却正常。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [exe 图标与 Tk 窗口图标是两回事](../pitfalls/022-exe-vs-window-icon.md) | exe 文件图标正确，打开后窗口标题栏/任务栏还是 Tk 默认图标。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [--windowed 的 exe 没有可用的 stderr](../pitfalls/025-windowed-no-stderr.md) | 双击 exe 没反应，任务管理器里有进程；没有任何错误提示。 | `general` | 0/0/0 | active |
| medium | [.bat 可以直接当 subprocess 的 args[0]](../pitfalls/026-bat-as-subprocess-target.md) | 用 .bat 做「必崩启动器」时找不到路径（返回 1），或计数器多出 CR 导致判断失败。 | `general` | 0/0/0 | active |
| medium | [跨进程的时序断言要能证伪](../pitfalls/027-cross-process-timing-assertions.md) | 同一条冒烟用例有时通过有时失败，崩溃次数每次不同。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [读 Win32 PE 资源前一律先绝对化路径](../pitfalls/028-win32-resource-absolute-path.md) | exe 版本资源像没写进去；GetFileVersionInfoSizeW 返回 0 但不报错。 | `general` | 0/0/0 | active |
| medium | [界面下拉别维护「显示值 / 实际值」两张表](../pitfalls/031-dropdown-single-source.md) | 下拉框显示英文裸值，中文选项从未出现；另一张表成了死代码。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [架构结论必须由脚本量出来，第一个数字一定要怀疑](../pitfalls/041-architecture-metrics-first-number.md) | Ca/Ce/环的数字与代码直觉不符；改了解析器后前后数字不可比。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [打桩验证必须断言打桩真的生效](../pitfalls/042-stub-verification-must-verify.md) | 号称「已用打桩验证」的测试，实际被测代码从未被改坏。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [兜底类的文档承诺要对照实现验一遍，并连着下一个环节](../pitfalls/045-fallback-docstring-verify.md) | 状态文件损坏时开机认领静默失效；windowed 版没有 stderr，连日志都没有。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [方案选型先检索再定，第一个想法不等于方案](../pitfalls/046-research-before-solution.md) | 自研锁文件在崩溃后留下残锁，PID 复用导致误判，或 check-then-create 竞态。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [动态增删的行必须由一处集中重排，不能拿列表长度当网格行号](../pitfalls/047-tkinter-dynamic-grid-rows.md) | 模型里有 3 段，界面只画得出段 1 和段 3；单测全绿。 | `general` | 0/0/0 | active |
| medium | [wrap=none 的 Text + 只有竖向滚动条会静默裁掉长行](../pitfalls/048-text-wrap-none-clips.md) | 日志里看不到完整错误行，横向也没有滚动条；复制出来却是完整的。 | `general` | 0/0/0 | active |
| medium | [int(x or 1) 会把有意义的 0 当成没填](../pitfalls/049-int-or-default-zero.md) | 用户写「每 5 帧」或 0（不限）却得到每帧都渲；界面与 CLI 行为不一致。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [同一个展开规则必须收成一个原语，两条入口都调它](../pitfalls/050-single-expansion-primitive.md) | CLI 渲的帧与界面显示的帧不一致；两边单测各自都绿。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [Blender 5.x 的 Action 已经没有 fcurves](../pitfalls/051-blender-action-fcurves.md) | 造测试场景时报 'Action' object has no attribute 'fcurves'，且异常被 Blender 吞掉只剩「文件不存在」。 | `version:5.2` | 0/0/0 | active |
| medium | [ttk image 元素不持有 Python 对象，PhotoImage 被 GC 就画不出来](../pitfalls/052-ttk-image-gc.md) | 界面上复选框凭空消失；reqwidth 量出来仍正常，日志无异常。 | `general` | 0/0/0 | active |
| medium | [ttk 样式选项配了不生效也不报错](../pitfalls/053-ttk-style-options-silent.md) | 改了选中颜色界面毫无变化；没有报错，代码看起来也合理。 | `general` | 0/0/0 | active |
| medium | [重置一个对象只能有一份代码，手写清单一定会漏字段](../pitfalls/055-reset-single-source.md) | 停止后再开始，状态栏整轮显示上一轮的取消状态与用时；单测全绿。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [Cycles 的设备是两段信息，单读一段会显示空白](../pitfalls/064-cycles-device-two-parts.md) | GPU 工程在设备下拉里显示空白；读配置看起来成功。 | `version:5.2` | 0/0/0 | active |
| medium | [--ui=legacy 里的 legacy 指的是 v2 新界面](../pitfalls/067-ui-legacy-name-inverted.md) | 按注释改 --ui=legacy，实际动到的是新界面；两个模式的行为与预期相反。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [界面列表控件必须在启动时从存档回填一次](../pitfalls/069-list-backfill-on-start.md) | 打开程序队列是空的；添加工程后旧项突然一起出现，像被自动加载。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [废弃一套界面要连带清掉开关、标记、恒真分支、测试、依赖](../pitfalls/073-remove-ui-five-things.md) | 删了旧界面仍有 --ui 参数；7 处 else 分支成死代码；requirements 还列着无人用的 Pillow。 | `project:blender-render-console` | 0/0/0 | active |
| medium | [读配置缓存不能只比 mtime，必须加 size 与工具路径](../pitfalls/075-inspect-cache-key.md) | 工程内容已变，读配置仍返回旧引擎/采样；或换了 Blender 版本仍读上一版结果。 | `project:blender-render-console` | 0/0/0 | active |
| low | [耦合指标要按边集合读，不能只比计数大小](../pitfalls/043-coupling-read-edge-set.md) | 重构后指标降了 1，实际是去掉 cli、加上包根，依赖质量没改善。 | `project:blender-render-console` | 0/0/0 | active |
| low | [clam 滚动条的粗细由 -arrowsize 决定](../pitfalls/054-clam-scrollbar-arrowsize.md) | 想调细滚动条找不到选项；调了 width 没反应。 | `general` | 0/0/0 | active |
| low | [文件太长不等于要拆分，先分清职责混乱还是历史兼容层](../pitfalls/070-file-length-not-split-signal.md) | 按行数硬拆成 mixin，改业务要改多处，反而破坏「业务只改一处」的约定。 | `project:blender-render-console` | 0/0/0 | active |

## 已解决（0）

（无）

## 按适用范围

### `docs.index`

- [打桩验证必须断言打桩真的生效](../pitfalls/042-stub-verification-must-verify.md)（medium）

### `docs.walkthrough.audit-deadcode-r1`

- [上游算出来、下游没人接就是死字段](../pitfalls/056-dead-field-no-consumer.md)（critical）
- [新模块名不能撞标准库名](../pitfalls/060-module-name-stdlib-shadow.md)（critical）
- [测试替身与真实现的常量表会分叉，且分叉时全绿](../pitfalls/044-fake-vs-real-constant-drift.md)（high）
- [同一个方法定义两次，后一份静默覆盖前一份](../pitfalls/072-duplicate-method-override.md)（high）
- [同一个展开规则必须收成一个原语，两条入口都调它](../pitfalls/050-single-expansion-primitive.md)（medium）
- [废弃一套界面要连带清掉开关、标记、恒真分支、测试、依赖](../pitfalls/073-remove-ui-five-things.md)（medium）

### `docs.walkthrough.capabilities`

- [必须加 --python-exit-code 1，否则异常被吞成成功](../pitfalls/005-python-exit-code.md)（critical）
- [输出路径必须自己替换 ####，两边都不能交给 Blender](../pitfalls/009-output-path-hash-replacement.md)（critical）
- [指定场景必须回读校验](../pitfalls/029-scene-activation-verify.md)（critical）
- [崩溃后接着渲要反向设计，不能靠崩溃时打标记](../pitfalls/032-crash-resume-reverse-design.md)（critical）
- [影响出图内容的字段必须同步进任务签名](../pitfalls/061-task-signature-new-fields.md)（critical）
- [demo/自检绝不能写用户真实存档，存档里的可执行路径不能无条件信任](../pitfalls/062-demo-must-not-touch-real-store.md)（critical）
- [Blender 5.2 的进度输出格式与 4.x 完全不同](../pitfalls/001-blender-5-progress-format.md)（high）
- [驱动脚本的每个输出行都要 flush](../pitfalls/004-flush-stdout-lines.md)（high）
- [tkinter sidecar 的 DLL 必须整包收](../pitfalls/008-tkinter-sidecar-dll-bundle.md)（high）
- [别拿 RenderSettings.engine 的 enum_items 当能力清单](../pitfalls/010-engine-enum-not-capability.md)（high）
- [单帧重试额度只能在收到该帧 frame_start 时 +1](../pitfalls/011-per-frame-retry-accounting.md)（high）
- [读 Blender stdout 要按 \r 切行](../pitfalls/012-stdout-split-on-cr.md)（high）
- [main.py 必须先自举再 import gui](../pitfalls/015-bootstrap-before-gui-import.md)（high）
- [打包后 .py 源码不在磁盘上](../pitfalls/017-pyinstaller-source-not-on-disk.md)（high）
- [PyInstaller datas 的元组顺序是（源路径, 目标目录）](../pitfalls/018-pyinstaller-datas-order.md)（high）
- [exe 里带 tkinter 要整棵 tcl 目录](../pitfalls/019-tkinter-tcl-tree.md)（high）
- [ctypes 调 Win32 必须先设 argtypes](../pitfalls/021-ctypes-argtypes-win32.md)（high）
- [控制台符号要挑 cp936 编得出来的](../pitfalls/023-cp936-console-symbols.md)（high）
- [静默吞异常的地方必须留痕](../pitfalls/024-silent-exception-needs-trace.md)（high）
- [// 是相对 .blend 目录，不是绝对路径](../pitfalls/030-double-slash-blend-relative.md)（high）
- [存档要存能重建任务的全部东西，而不是 JobConfig](../pitfalls/033-archive-full-task-definition.md)（high）
- [开机自启只写 HKCU，且必须识别登记项指向别处](../pitfalls/034-autostart-hkcu-path-check.md)（high）
- [会被另一个进程/时刻使用的路径，一律在配置诞生时绝对化](../pitfalls/036-absolutize-paths-at-config-time.md)（high）
- [Run 项的数据值上限 260 个字符](../pitfalls/037-run-key-260-char-limit.md)（high）
- [失败与崩溃不能共用同一套自动重试策略](../pitfalls/038-failure-vs-crash-retry.md)（high）
- [系统盘写满会让机器卡在登录，水位要单独设高](../pitfalls/040-system-drive-full-watermark.md)（high）
- [用户主动停止和真的失败必须分开记账](../pitfalls/057-cancel-vs-crash-accounting.md)（high）
- [输出格式的合法位数只能运行时实测，换格式会顺手改位数](../pitfalls/059-output-format-depth-runtime.md)（high）
- [frozen 下 import tkinter 之前必须先挂 _brc](../pitfalls/063-frozen-apply-env-before-tkinter.md)（high）
- [换配置/存档目录时必须迁移旧用户数据](../pitfalls/068-config-dir-with-migration.md)（high）
- [windowed 打包后任何「打印异常」都等于人间蒸发](../pitfalls/071-windowed-crashlog-hooks.md)（high）
- [打包期间不许改源码，否则版本号会在同一个构建里读到两个值](../pitfalls/074-freeze-source-during-build.md)（high）
- [新增配置字段必须同时改三处，漏掉 from_dict 就是续跑时参数悄悄变了](../pitfalls/076-new-config-field-three-places.md)（high）
- [Blender 自带的 Remaining 是帧内剩余，不是队列总剩余](../pitfalls/002-blender-remaining-not-total.md)（medium）
- [首帧必须从 ETA 基线里剔除](../pitfalls/003-first-frame-eta-baseline.md)（medium）
- [reg.exe 在黑名单里，不能用注册表探测 Blender](../pitfalls/006-reg-exe-blacklisted.md)（medium）
- [本机 MSI 服务不可用，别依赖 .msi 安装路线](../pitfalls/007-msi-service-unavailable.md)（medium）
- [Blender 默认输出路径 /tmp 等于没设置](../pitfalls/016-blender-tmp-default-path.md)（medium）
- [--windowed 的 exe 没有可用的 stderr](../pitfalls/025-windowed-no-stderr.md)（medium）
- [.bat 可以直接当 subprocess 的 args[0]](../pitfalls/026-bat-as-subprocess-target.md)（medium）
- [跨进程的时序断言要能证伪](../pitfalls/027-cross-process-timing-assertions.md)（medium）
- [读 Win32 PE 资源前一律先绝对化路径](../pitfalls/028-win32-resource-absolute-path.md)（medium）
- [兜底类的文档承诺要对照实现验一遍，并连着下一个环节](../pitfalls/045-fallback-docstring-verify.md)（medium）
- [方案选型先检索再定，第一个想法不等于方案](../pitfalls/046-research-before-solution.md)（medium）
- [int(x or 1) 会把有意义的 0 当成没填](../pitfalls/049-int-or-default-zero.md)（medium）
- [Blender 5.x 的 Action 已经没有 fcurves](../pitfalls/051-blender-action-fcurves.md)（medium）
- [Cycles 的设备是两段信息，单读一段会显示空白](../pitfalls/064-cycles-device-two-parts.md)（medium）
- [读配置缓存不能只比 mtime，必须加 size 与工具路径](../pitfalls/075-inspect-cache-key.md)（medium）

### `docs.walkthrough.optimization-roadmap`

- [架构结论必须由脚本量出来，第一个数字一定要怀疑](../pitfalls/041-architecture-metrics-first-number.md)（medium）
- [耦合指标要按边集合读，不能只比计数大小](../pitfalls/043-coupling-read-edge-set.md)（low）
- [文件太长不等于要拆分，先分清职责混乱还是历史兼容层](../pitfalls/070-file-length-not-split-signal.md)（low）

### `docs.walkthrough.report-r2`

- [界面耗时操作一律后台线程 + 事件回主线程](../pitfalls/014-tkinter-background-thread-events.md)（high）
- [界面开关不通电是本项目最容易犯的 bug](../pitfalls/035-ui-switch-not-wired.md)（high）
- [一直重启要把限次参数默认成不限，但不能删掉兜底](../pitfalls/039-unlimited-restart-defaults.md)（high）
- [一个结果载荷被多处解释，必须写下谁优先](../pitfalls/058-payload-priority-rule.md)（high）
- [tkinter after 心跳里任何异常都会让界面永久假死](../pitfalls/065-tkinter-after-heartbeat-finally.md)（high）
- [重读配置不能覆盖用户手选](../pitfalls/066-form-reload-preserve-edits.md)（high）
- [有 UI 有数据结构不等于功能接通，查开关变量有没有被置真](../pitfalls/077-ui-state-machine-wiring.md)（high）
- [ttk 深色主题必须先切 clam](../pitfalls/013-ttk-clam-theme-first.md)（medium）
- [小图标不能靠等比缩放](../pitfalls/020-icon-scaling-per-size.md)（medium）
- [exe 图标与 Tk 窗口图标是两回事](../pitfalls/022-exe-vs-window-icon.md)（medium）
- [界面下拉别维护「显示值 / 实际值」两张表](../pitfalls/031-dropdown-single-source.md)（medium）
- [动态增删的行必须由一处集中重排，不能拿列表长度当网格行号](../pitfalls/047-tkinter-dynamic-grid-rows.md)（medium）
- [wrap=none 的 Text + 只有竖向滚动条会静默裁掉长行](../pitfalls/048-text-wrap-none-clips.md)（medium）
- [ttk image 元素不持有 Python 对象，PhotoImage 被 GC 就画不出来](../pitfalls/052-ttk-image-gc.md)（medium）
- [ttk 样式选项配了不生效也不报错](../pitfalls/053-ttk-style-options-silent.md)（medium）
- [重置一个对象只能有一份代码，手写清单一定会漏字段](../pitfalls/055-reset-single-source.md)（medium）
- [--ui=legacy 里的 legacy 指的是 v2 新界面](../pitfalls/067-ui-legacy-name-inverted.md)（medium）
- [界面列表控件必须在启动时从存档回填一次](../pitfalls/069-list-backfill-on-start.md)（medium）
- [clam 滚动条的粗细由 -arrowsize 决定](../pitfalls/054-clam-scrollbar-arrowsize.md)（low）


## 按 scope

### `general`（21）

- [界面耗时操作一律后台线程 + 事件回主线程](../pitfalls/014-tkinter-background-thread-events.md)（high）
- [打包后 .py 源码不在磁盘上](../pitfalls/017-pyinstaller-source-not-on-disk.md)（high）
- [PyInstaller datas 的元组顺序是（源路径, 目标目录）](../pitfalls/018-pyinstaller-datas-order.md)（high）
- [exe 里带 tkinter 要整棵 tcl 目录](../pitfalls/019-tkinter-tcl-tree.md)（high）
- [ctypes 调 Win32 必须先设 argtypes](../pitfalls/021-ctypes-argtypes-win32.md)（high）
- [控制台符号要挑 cp936 编得出来的](../pitfalls/023-cp936-console-symbols.md)（high）
- [开机自启只写 HKCU，且必须识别登记项指向别处](../pitfalls/034-autostart-hkcu-path-check.md)（high）
- [Run 项的数据值上限 260 个字符](../pitfalls/037-run-key-260-char-limit.md)（high）
- [系统盘写满会让机器卡在登录，水位要单独设高](../pitfalls/040-system-drive-full-watermark.md)（high）
- [frozen 下 import tkinter 之前必须先挂 _brc](../pitfalls/063-frozen-apply-env-before-tkinter.md)（high）
- [tkinter after 心跳里任何异常都会让界面永久假死](../pitfalls/065-tkinter-after-heartbeat-finally.md)（high）
- [windowed 打包后任何「打印异常」都等于人间蒸发](../pitfalls/071-windowed-crashlog-hooks.md)（high）
- [ttk 深色主题必须先切 clam](../pitfalls/013-ttk-clam-theme-first.md)（medium）
- [--windowed 的 exe 没有可用的 stderr](../pitfalls/025-windowed-no-stderr.md)（medium）
- [.bat 可以直接当 subprocess 的 args[0]](../pitfalls/026-bat-as-subprocess-target.md)（medium）
- [读 Win32 PE 资源前一律先绝对化路径](../pitfalls/028-win32-resource-absolute-path.md)（medium）
- [动态增删的行必须由一处集中重排，不能拿列表长度当网格行号](../pitfalls/047-tkinter-dynamic-grid-rows.md)（medium）
- [wrap=none 的 Text + 只有竖向滚动条会静默裁掉长行](../pitfalls/048-text-wrap-none-clips.md)（medium）
- [ttk image 元素不持有 Python 对象，PhotoImage 被 GC 就画不出来](../pitfalls/052-ttk-image-gc.md)（medium）
- [ttk 样式选项配了不生效也不报错](../pitfalls/053-ttk-style-options-silent.md)（medium）
- [clam 滚动条的粗细由 -arrowsize 决定](../pitfalls/054-clam-scrollbar-arrowsize.md)（low）

### `project:blender-render-console`（45）

- [崩溃后接着渲要反向设计，不能靠崩溃时打标记](../pitfalls/032-crash-resume-reverse-design.md)（critical）
- [上游算出来、下游没人接就是死字段](../pitfalls/056-dead-field-no-consumer.md)（critical）
- [新模块名不能撞标准库名](../pitfalls/060-module-name-stdlib-shadow.md)（critical）
- [影响出图内容的字段必须同步进任务签名](../pitfalls/061-task-signature-new-fields.md)（critical）
- [demo/自检绝不能写用户真实存档，存档里的可执行路径不能无条件信任](../pitfalls/062-demo-must-not-touch-real-store.md)（critical）
- [驱动脚本的每个输出行都要 flush](../pitfalls/004-flush-stdout-lines.md)（high）
- [tkinter sidecar 的 DLL 必须整包收](../pitfalls/008-tkinter-sidecar-dll-bundle.md)（high）
- [单帧重试额度只能在收到该帧 frame_start 时 +1](../pitfalls/011-per-frame-retry-accounting.md)（high）
- [读 Blender stdout 要按 \r 切行](../pitfalls/012-stdout-split-on-cr.md)（high）
- [main.py 必须先自举再 import gui](../pitfalls/015-bootstrap-before-gui-import.md)（high）
- [静默吞异常的地方必须留痕](../pitfalls/024-silent-exception-needs-trace.md)（high）
- [存档要存能重建任务的全部东西，而不是 JobConfig](../pitfalls/033-archive-full-task-definition.md)（high）
- [界面开关不通电是本项目最容易犯的 bug](../pitfalls/035-ui-switch-not-wired.md)（high）
- [会被另一个进程/时刻使用的路径，一律在配置诞生时绝对化](../pitfalls/036-absolutize-paths-at-config-time.md)（high）
- [失败与崩溃不能共用同一套自动重试策略](../pitfalls/038-failure-vs-crash-retry.md)（high）
- [一直重启要把限次参数默认成不限，但不能删掉兜底](../pitfalls/039-unlimited-restart-defaults.md)（high）
- [测试替身与真实现的常量表会分叉，且分叉时全绿](../pitfalls/044-fake-vs-real-constant-drift.md)（high）
- [用户主动停止和真的失败必须分开记账](../pitfalls/057-cancel-vs-crash-accounting.md)（high）
- [一个结果载荷被多处解释，必须写下谁优先](../pitfalls/058-payload-priority-rule.md)（high）
- [重读配置不能覆盖用户手选](../pitfalls/066-form-reload-preserve-edits.md)（high）
- [换配置/存档目录时必须迁移旧用户数据](../pitfalls/068-config-dir-with-migration.md)（high）
- [同一个方法定义两次，后一份静默覆盖前一份](../pitfalls/072-duplicate-method-override.md)（high）
- [打包期间不许改源码，否则版本号会在同一个构建里读到两个值](../pitfalls/074-freeze-source-during-build.md)（high）
- [新增配置字段必须同时改三处，漏掉 from_dict 就是续跑时参数悄悄变了](../pitfalls/076-new-config-field-three-places.md)（high）
- [有 UI 有数据结构不等于功能接通，查开关变量有没有被置真](../pitfalls/077-ui-state-machine-wiring.md)（high）
- [首帧必须从 ETA 基线里剔除](../pitfalls/003-first-frame-eta-baseline.md)（medium）
- [reg.exe 在黑名单里，不能用注册表探测 Blender](../pitfalls/006-reg-exe-blacklisted.md)（medium）
- [本机 MSI 服务不可用，别依赖 .msi 安装路线](../pitfalls/007-msi-service-unavailable.md)（medium）
- [小图标不能靠等比缩放](../pitfalls/020-icon-scaling-per-size.md)（medium）
- [exe 图标与 Tk 窗口图标是两回事](../pitfalls/022-exe-vs-window-icon.md)（medium）
- [跨进程的时序断言要能证伪](../pitfalls/027-cross-process-timing-assertions.md)（medium）
- [界面下拉别维护「显示值 / 实际值」两张表](../pitfalls/031-dropdown-single-source.md)（medium）
- [架构结论必须由脚本量出来，第一个数字一定要怀疑](../pitfalls/041-architecture-metrics-first-number.md)（medium）
- [打桩验证必须断言打桩真的生效](../pitfalls/042-stub-verification-must-verify.md)（medium）
- [兜底类的文档承诺要对照实现验一遍，并连着下一个环节](../pitfalls/045-fallback-docstring-verify.md)（medium）
- [方案选型先检索再定，第一个想法不等于方案](../pitfalls/046-research-before-solution.md)（medium）
- [int(x or 1) 会把有意义的 0 当成没填](../pitfalls/049-int-or-default-zero.md)（medium）
- [同一个展开规则必须收成一个原语，两条入口都调它](../pitfalls/050-single-expansion-primitive.md)（medium）
- [重置一个对象只能有一份代码，手写清单一定会漏字段](../pitfalls/055-reset-single-source.md)（medium）
- [--ui=legacy 里的 legacy 指的是 v2 新界面](../pitfalls/067-ui-legacy-name-inverted.md)（medium）
- [界面列表控件必须在启动时从存档回填一次](../pitfalls/069-list-backfill-on-start.md)（medium）
- [废弃一套界面要连带清掉开关、标记、恒真分支、测试、依赖](../pitfalls/073-remove-ui-five-things.md)（medium）
- [读配置缓存不能只比 mtime，必须加 size 与工具路径](../pitfalls/075-inspect-cache-key.md)（medium）
- [耦合指标要按边集合读，不能只比计数大小](../pitfalls/043-coupling-read-edge-set.md)（low）
- [文件太长不等于要拆分，先分清职责混乱还是历史兼容层](../pitfalls/070-file-length-not-split-signal.md)（low）

### `version:5.2`（11）

- [必须加 --python-exit-code 1，否则异常被吞成成功](../pitfalls/005-python-exit-code.md)（critical）
- [输出路径必须自己替换 ####，两边都不能交给 Blender](../pitfalls/009-output-path-hash-replacement.md)（critical）
- [指定场景必须回读校验](../pitfalls/029-scene-activation-verify.md)（critical）
- [Blender 5.2 的进度输出格式与 4.x 完全不同](../pitfalls/001-blender-5-progress-format.md)（high）
- [别拿 RenderSettings.engine 的 enum_items 当能力清单](../pitfalls/010-engine-enum-not-capability.md)（high）
- [// 是相对 .blend 目录，不是绝对路径](../pitfalls/030-double-slash-blend-relative.md)（high）
- [输出格式的合法位数只能运行时实测，换格式会顺手改位数](../pitfalls/059-output-format-depth-runtime.md)（high）
- [Blender 自带的 Remaining 是帧内剩余，不是队列总剩余](../pitfalls/002-blender-remaining-not-total.md)（medium）
- [Blender 默认输出路径 /tmp 等于没设置](../pitfalls/016-blender-tmp-default-path.md)（medium）
- [Blender 5.x 的 Action 已经没有 fcurves](../pitfalls/051-blender-action-fcurves.md)（medium）
- [Cycles 的设备是两段信息，单读一段会显示空白](../pitfalls/064-cycles-device-two-parts.md)（medium）
