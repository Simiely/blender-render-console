---
id: docs.pitfalls.index
title: "踩坑索引（按主题）"
summary: "77 条关键坑按主题分组的人工索引；每条链接到独立坑页。"
type: reference
kind: index
status: active
owner: "@platform"
topics: [blender, rendering, process]
source_type: doc
source: rules/关键坑.md
last_reviewed: 2026-12-04
related: []
---

# 踩坑索引（按主题）

> 按严重度 / scope / 曝光计数的表格见 [生成索引](../_generated/pitfalls.md)。
> 本页按主题分组，便于开工前扫读；每条坑的权威内容在独立页。
> 共 77 条；编号与 `rules/关键坑.md` 的 `legacy_ref` 对应。

## Blender 与渲染（14）

- [P-001 Blender 5.2 的进度输出格式与 4.x 完全不同](001-blender-5-progress-format.md)（`high`）
- [P-002 Blender 自带的 Remaining 是帧内剩余，不是队列总剩余](002-blender-remaining-not-total.md)（`medium`）
- [P-003 首帧必须从 ETA 基线里剔除](003-first-frame-eta-baseline.md)（`medium`）
- [P-005 必须加 --python-exit-code 1，否则异常被吞成成功](005-python-exit-code.md)（`critical`）
- [P-009 输出路径必须自己替换 ####，两边都不能交给 Blender](009-output-path-hash-replacement.md)（`critical`）
- [P-010 别拿 RenderSettings.engine 的 enum_items 当能力清单](010-engine-enum-not-capability.md)（`high`）
- [P-016 Blender 默认输出路径 /tmp 等于没设置](016-blender-tmp-default-path.md)（`medium`）
- [P-029 指定场景必须回读校验](029-scene-activation-verify.md)（`critical`）
- [P-030 // 是相对 .blend 目录，不是绝对路径](030-double-slash-blend-relative.md)（`high`）
- [P-036 会被另一个进程/时刻使用的路径，一律在配置诞生时绝对化](036-absolutize-paths-at-config-time.md)（`high`）
- [P-040 系统盘写满会让机器卡在登录，水位要单独设高](040-system-drive-full-watermark.md)（`high`）
- [P-051 Blender 5.x 的 Action 已经没有 fcurves](051-blender-action-fcurves.md)（`medium`）
- [P-059 输出格式的合法位数只能运行时实测，换格式会顺手改位数](059-output-format-depth-runtime.md)（`high`）
- [P-064 Cycles 的设备是两段信息，单读一段会显示空白](064-cycles-device-two-parts.md)（`medium`）

## 界面与 tkinter（24）

- [P-008 tkinter sidecar 的 DLL 必须整包收](008-tkinter-sidecar-dll-bundle.md)（`high`）
- [P-013 ttk 深色主题必须先切 clam](013-ttk-clam-theme-first.md)（`medium`）
- [P-014 界面耗时操作一律后台线程 + 事件回主线程](014-tkinter-background-thread-events.md)（`high`）
- [P-015 main.py 必须先自举再 import gui](015-bootstrap-before-gui-import.md)（`high`）
- [P-019 exe 里带 tkinter 要整棵 tcl 目录](019-tkinter-tcl-tree.md)（`high`）
- [P-020 小图标不能靠等比缩放](020-icon-scaling-per-size.md)（`medium`）
- [P-022 exe 图标与 Tk 窗口图标是两回事](022-exe-vs-window-icon.md)（`medium`）
- [P-031 界面下拉别维护「显示值 / 实际值」两张表](031-dropdown-single-source.md)（`medium`）
- [P-035 界面开关不通电是本项目最容易犯的 bug](035-ui-switch-not-wired.md)（`high`）
- [P-039 一直重启要把限次参数默认成不限，但不能删掉兜底](039-unlimited-restart-defaults.md)（`high`）
- [P-047 动态增删的行必须由一处集中重排，不能拿列表长度当网格行号](047-tkinter-dynamic-grid-rows.md)（`medium`）
- [P-048 wrap=none 的 Text + 只有竖向滚动条会静默裁掉长行](048-text-wrap-none-clips.md)（`medium`）
- [P-049 int(x or 1) 会把有意义的 0 当成没填](049-int-or-default-zero.md)（`medium`）
- [P-052 ttk image 元素不持有 Python 对象，PhotoImage 被 GC 就画不出来](052-ttk-image-gc.md)（`medium`）
- [P-053 ttk 样式选项配了不生效也不报错](053-ttk-style-options-silent.md)（`medium`）
- [P-054 clam 滚动条的粗细由 -arrowsize 决定](054-clam-scrollbar-arrowsize.md)（`low`）
- [P-055 重置一个对象只能有一份代码，手写清单一定会漏字段](055-reset-single-source.md)（`medium`）
- [P-063 frozen 下 import tkinter 之前必须先挂 _brc](063-frozen-apply-env-before-tkinter.md)（`high`）
- [P-065 tkinter after 心跳里任何异常都会让界面永久假死](065-tkinter-after-heartbeat-finally.md)（`high`）
- [P-066 重读配置不能覆盖用户手选](066-form-reload-preserve-edits.md)（`high`）
- [P-067 --ui=legacy 里的 legacy 指的是 v2 新界面](067-ui-legacy-name-inverted.md)（`medium`）
- [P-069 界面列表控件必须在启动时从存档回填一次](069-list-backfill-on-start.md)（`medium`）
- [P-072 同一个方法定义两次，后一份静默覆盖前一份](072-duplicate-method-override.md)（`high`）
- [P-077 有 UI 有数据结构不等于功能接通，查开关变量有没有被置真](077-ui-state-machine-wiring.md)（`high`）

## Windows 与打包（17）

- [P-006 reg.exe 在黑名单里，不能用注册表探测 Blender](006-reg-exe-blacklisted.md)（`medium`）
- [P-007 本机 MSI 服务不可用，别依赖 .msi 安装路线](007-msi-service-unavailable.md)（`medium`）
- [P-017 打包后 .py 源码不在磁盘上](017-pyinstaller-source-not-on-disk.md)（`high`）
- [P-018 PyInstaller datas 的元组顺序是（源路径, 目标目录）](018-pyinstaller-datas-order.md)（`high`）
- [P-021 ctypes 调 Win32 必须先设 argtypes](021-ctypes-argtypes-win32.md)（`high`）
- [P-023 控制台符号要挑 cp936 编得出来的](023-cp936-console-symbols.md)（`high`）
- [P-025 --windowed 的 exe 没有可用的 stderr](025-windowed-no-stderr.md)（`medium`）
- [P-026 .bat 可以直接当 subprocess 的 args[0]](026-bat-as-subprocess-target.md)（`medium`）
- [P-028 读 Win32 PE 资源前一律先绝对化路径](028-win32-resource-absolute-path.md)（`medium`）
- [P-034 开机自启只写 HKCU，且必须识别登记项指向别处](034-autostart-hkcu-path-check.md)（`high`）
- [P-037 Run 项的数据值上限 260 个字符](037-run-key-260-char-limit.md)（`high`）
- [P-046 方案选型先检索再定，第一个想法不等于方案](046-research-before-solution.md)（`medium`）
- [P-060 新模块名不能撞标准库名](060-module-name-stdlib-shadow.md)（`critical`）
- [P-068 换配置/存档目录时必须迁移旧用户数据](068-config-dir-with-migration.md)（`high`）
- [P-071 windowed 打包后任何「打印异常」都等于人间蒸发](071-windowed-crashlog-hooks.md)（`high`）
- [P-073 废弃一套界面要连带清掉开关、标记、恒真分支、测试、依赖](073-remove-ui-five-things.md)（`medium`）
- [P-074 打包期间不许改源码，否则版本号会在同一个构建里读到两个值](074-freeze-source-during-build.md)（`high`）

## 续跑、存档与状态（16）

- [P-004 驱动脚本的每个输出行都要 flush](004-flush-stdout-lines.md)（`high`）
- [P-011 单帧重试额度只能在收到该帧 frame_start 时 +1](011-per-frame-retry-accounting.md)（`high`）
- [P-012 读 Blender stdout 要按 \r 切行](012-stdout-split-on-cr.md)（`high`）
- [P-027 跨进程的时序断言要能证伪](027-cross-process-timing-assertions.md)（`medium`）
- [P-032 崩溃后接着渲要反向设计，不能靠崩溃时打标记](032-crash-resume-reverse-design.md)（`critical`）
- [P-033 存档要存能重建任务的全部东西，而不是 JobConfig](033-archive-full-task-definition.md)（`high`）
- [P-038 失败与崩溃不能共用同一套自动重试策略](038-failure-vs-crash-retry.md)（`high`）
- [P-042 打桩验证必须断言打桩真的生效](042-stub-verification-must-verify.md)（`medium`）
- [P-045 兜底类的文档承诺要对照实现验一遍，并连着下一个环节](045-fallback-docstring-verify.md)（`medium`）
- [P-057 用户主动停止和真的失败必须分开记账](057-cancel-vs-crash-accounting.md)（`high`）
- [P-058 一个结果载荷被多处解释，必须写下谁优先](058-payload-priority-rule.md)（`high`）
- [P-061 影响出图内容的字段必须同步进任务签名](061-task-signature-new-fields.md)（`critical`）
- [P-062 demo/自检绝不能写用户真实存档，存档里的可执行路径不能无条件信任](062-demo-must-not-touch-real-store.md)（`critical`）
- [P-070 文件太长不等于要拆分，先分清职责混乱还是历史兼容层](070-file-length-not-split-signal.md)（`low`）
- [P-075 读配置缓存不能只比 mtime，必须加 size 与工具路径](075-inspect-cache-key.md)（`medium`）
- [P-076 新增配置字段必须同时改三处，漏掉 from_dict 就是续跑时参数悄悄变了](076-new-config-field-three-places.md)（`high`）

## 工程方法与测试（6）

- [P-024 静默吞异常的地方必须留痕](024-silent-exception-needs-trace.md)（`high`）
- [P-041 架构结论必须由脚本量出来，第一个数字一定要怀疑](041-architecture-metrics-first-number.md)（`medium`）
- [P-043 耦合指标要按边集合读，不能只比计数大小](043-coupling-read-edge-set.md)（`low`）
- [P-044 测试替身与真实现的常量表会分叉，且分叉时全绿](044-fake-vs-real-constant-drift.md)（`high`）
- [P-050 同一个展开规则必须收成一个原语，两条入口都调它](050-single-expansion-primitive.md)（`medium`）
- [P-056 上游算出来、下游没人接就是死字段](056-dead-field-no-consumer.md)（`critical`）
