---
id: docs.generated.backlinks
title: 反向链接
summary: 从 related 与 pitfall 的 applies_to 自动派生的反向链接；勿手改。
type: reference
kind: index
status: active
owner: "@platform"
source_type: doc
source: schema/taxonomy.json
last_reviewed: 2026-11-11
related: []
---

# 反向链接

> 生成文件，勿手改。方向性关系只存一侧，本页是派生结果；对称关系按规范边去重。
> `applies_to` 是 pitfall 的专用字段，可指向页面 id 或技能 name；技能没有页面可链，故只出现在目标列。

| 目标 id / 技能 | 来源 id | 关系 | 来源页面 |
|---|---|---|---|
| `docs.index` | [打桩验证必须断言打桩真的生效](../pitfalls/042-stub-verification-must-verify.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/042-stub-verification-must-verify.md` |
| `docs.walkthrough.audit-deadcode-r1` | [测试替身与真实现的常量表会分叉，且分叉时全绿](../pitfalls/044-fake-vs-real-constant-drift.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/044-fake-vs-real-constant-drift.md` |
| `docs.walkthrough.audit-deadcode-r1` | [同一个展开规则必须收成一个原语，两条入口都调它](../pitfalls/050-single-expansion-primitive.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/050-single-expansion-primitive.md` |
| `docs.walkthrough.audit-deadcode-r1` | [上游算出来、下游没人接就是死字段](../pitfalls/056-dead-field-no-consumer.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/056-dead-field-no-consumer.md` |
| `docs.walkthrough.audit-deadcode-r1` | [新模块名不能撞标准库名](../pitfalls/060-module-name-stdlib-shadow.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/060-module-name-stdlib-shadow.md` |
| `docs.walkthrough.audit-deadcode-r1` | [同一个方法定义两次，后一份静默覆盖前一份](../pitfalls/072-duplicate-method-override.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/072-duplicate-method-override.md` |
| `docs.walkthrough.audit-deadcode-r1` | [废弃一套界面要连带清掉开关、标记、恒真分支、测试、依赖](../pitfalls/073-remove-ui-five-things.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/073-remove-ui-five-things.md` |
| `docs.walkthrough.capabilities` | [Blender 5.2 的进度输出格式与 4.x 完全不同](../pitfalls/001-blender-5-progress-format.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/001-blender-5-progress-format.md` |
| `docs.walkthrough.capabilities` | [Blender 自带的 Remaining 是帧内剩余，不是队列总剩余](../pitfalls/002-blender-remaining-not-total.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/002-blender-remaining-not-total.md` |
| `docs.walkthrough.capabilities` | [首帧必须从 ETA 基线里剔除](../pitfalls/003-first-frame-eta-baseline.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/003-first-frame-eta-baseline.md` |
| `docs.walkthrough.capabilities` | [驱动脚本的每个输出行都要 flush](../pitfalls/004-flush-stdout-lines.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/004-flush-stdout-lines.md` |
| `docs.walkthrough.capabilities` | [必须加 --python-exit-code 1，否则异常被吞成成功](../pitfalls/005-python-exit-code.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/005-python-exit-code.md` |
| `docs.walkthrough.capabilities` | [reg.exe 在黑名单里，不能用注册表探测 Blender](../pitfalls/006-reg-exe-blacklisted.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/006-reg-exe-blacklisted.md` |
| `docs.walkthrough.capabilities` | [本机 MSI 服务不可用，别依赖 .msi 安装路线](../pitfalls/007-msi-service-unavailable.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/007-msi-service-unavailable.md` |
| `docs.walkthrough.capabilities` | [tkinter sidecar 的 DLL 必须整包收](../pitfalls/008-tkinter-sidecar-dll-bundle.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/008-tkinter-sidecar-dll-bundle.md` |
| `docs.walkthrough.capabilities` | [输出路径必须自己替换 ####，两边都不能交给 Blender](../pitfalls/009-output-path-hash-replacement.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/009-output-path-hash-replacement.md` |
| `docs.walkthrough.capabilities` | [别拿 RenderSettings.engine 的 enum_items 当能力清单](../pitfalls/010-engine-enum-not-capability.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/010-engine-enum-not-capability.md` |
| `docs.walkthrough.capabilities` | [单帧重试额度只能在收到该帧 frame_start 时 +1](../pitfalls/011-per-frame-retry-accounting.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/011-per-frame-retry-accounting.md` |
| `docs.walkthrough.capabilities` | [读 Blender stdout 要按 \r 切行](../pitfalls/012-stdout-split-on-cr.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/012-stdout-split-on-cr.md` |
| `docs.walkthrough.capabilities` | [main.py 必须先自举再 import gui](../pitfalls/015-bootstrap-before-gui-import.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/015-bootstrap-before-gui-import.md` |
| `docs.walkthrough.capabilities` | [Blender 默认输出路径 /tmp 等于没设置](../pitfalls/016-blender-tmp-default-path.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/016-blender-tmp-default-path.md` |
| `docs.walkthrough.capabilities` | [打包后 .py 源码不在磁盘上](../pitfalls/017-pyinstaller-source-not-on-disk.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/017-pyinstaller-source-not-on-disk.md` |
| `docs.walkthrough.capabilities` | [PyInstaller datas 的元组顺序是（源路径, 目标目录）](../pitfalls/018-pyinstaller-datas-order.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/018-pyinstaller-datas-order.md` |
| `docs.walkthrough.capabilities` | [exe 里带 tkinter 要整棵 tcl 目录](../pitfalls/019-tkinter-tcl-tree.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/019-tkinter-tcl-tree.md` |
| `docs.walkthrough.capabilities` | [ctypes 调 Win32 必须先设 argtypes](../pitfalls/021-ctypes-argtypes-win32.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/021-ctypes-argtypes-win32.md` |
| `docs.walkthrough.capabilities` | [控制台符号要挑 cp936 编得出来的](../pitfalls/023-cp936-console-symbols.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/023-cp936-console-symbols.md` |
| `docs.walkthrough.capabilities` | [静默吞异常的地方必须留痕](../pitfalls/024-silent-exception-needs-trace.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/024-silent-exception-needs-trace.md` |
| `docs.walkthrough.capabilities` | [--windowed 的 exe 没有可用的 stderr](../pitfalls/025-windowed-no-stderr.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/025-windowed-no-stderr.md` |
| `docs.walkthrough.capabilities` | [.bat 可以直接当 subprocess 的 args[0]](../pitfalls/026-bat-as-subprocess-target.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/026-bat-as-subprocess-target.md` |
| `docs.walkthrough.capabilities` | [跨进程的时序断言要能证伪](../pitfalls/027-cross-process-timing-assertions.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/027-cross-process-timing-assertions.md` |
| `docs.walkthrough.capabilities` | [读 Win32 PE 资源前一律先绝对化路径](../pitfalls/028-win32-resource-absolute-path.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/028-win32-resource-absolute-path.md` |
| `docs.walkthrough.capabilities` | [指定场景必须回读校验](../pitfalls/029-scene-activation-verify.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/029-scene-activation-verify.md` |
| `docs.walkthrough.capabilities` | [// 是相对 .blend 目录，不是绝对路径](../pitfalls/030-double-slash-blend-relative.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/030-double-slash-blend-relative.md` |
| `docs.walkthrough.capabilities` | [崩溃后接着渲要反向设计，不能靠崩溃时打标记](../pitfalls/032-crash-resume-reverse-design.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/032-crash-resume-reverse-design.md` |
| `docs.walkthrough.capabilities` | [存档要存能重建任务的全部东西，而不是 JobConfig](../pitfalls/033-archive-full-task-definition.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/033-archive-full-task-definition.md` |
| `docs.walkthrough.capabilities` | [开机自启只写 HKCU，且必须识别登记项指向别处](../pitfalls/034-autostart-hkcu-path-check.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/034-autostart-hkcu-path-check.md` |
| `docs.walkthrough.capabilities` | [会被另一个进程/时刻使用的路径，一律在配置诞生时绝对化](../pitfalls/036-absolutize-paths-at-config-time.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/036-absolutize-paths-at-config-time.md` |
| `docs.walkthrough.capabilities` | [Run 项的数据值上限 260 个字符](../pitfalls/037-run-key-260-char-limit.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/037-run-key-260-char-limit.md` |
| `docs.walkthrough.capabilities` | [失败与崩溃不能共用同一套自动重试策略](../pitfalls/038-failure-vs-crash-retry.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/038-failure-vs-crash-retry.md` |
| `docs.walkthrough.capabilities` | [系统盘写满会让机器卡在登录，水位要单独设高](../pitfalls/040-system-drive-full-watermark.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/040-system-drive-full-watermark.md` |
| `docs.walkthrough.capabilities` | [兜底类的文档承诺要对照实现验一遍，并连着下一个环节](../pitfalls/045-fallback-docstring-verify.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/045-fallback-docstring-verify.md` |
| `docs.walkthrough.capabilities` | [方案选型先检索再定，第一个想法不等于方案](../pitfalls/046-research-before-solution.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/046-research-before-solution.md` |
| `docs.walkthrough.capabilities` | [int(x or 1) 会把有意义的 0 当成没填](../pitfalls/049-int-or-default-zero.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/049-int-or-default-zero.md` |
| `docs.walkthrough.capabilities` | [Blender 5.x 的 Action 已经没有 fcurves](../pitfalls/051-blender-action-fcurves.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/051-blender-action-fcurves.md` |
| `docs.walkthrough.capabilities` | [用户主动停止和真的失败必须分开记账](../pitfalls/057-cancel-vs-crash-accounting.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/057-cancel-vs-crash-accounting.md` |
| `docs.walkthrough.capabilities` | [输出格式的合法位数只能运行时实测，换格式会顺手改位数](../pitfalls/059-output-format-depth-runtime.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/059-output-format-depth-runtime.md` |
| `docs.walkthrough.capabilities` | [影响出图内容的字段必须同步进任务签名](../pitfalls/061-task-signature-new-fields.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/061-task-signature-new-fields.md` |
| `docs.walkthrough.capabilities` | [demo/自检绝不能写用户真实存档，存档里的可执行路径不能无条件信任](../pitfalls/062-demo-must-not-touch-real-store.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/062-demo-must-not-touch-real-store.md` |
| `docs.walkthrough.capabilities` | [frozen 下 import tkinter 之前必须先挂 _brc](../pitfalls/063-frozen-apply-env-before-tkinter.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/063-frozen-apply-env-before-tkinter.md` |
| `docs.walkthrough.capabilities` | [Cycles 的设备是两段信息，单读一段会显示空白](../pitfalls/064-cycles-device-two-parts.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/064-cycles-device-two-parts.md` |
| `docs.walkthrough.capabilities` | [换配置/存档目录时必须迁移旧用户数据](../pitfalls/068-config-dir-with-migration.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/068-config-dir-with-migration.md` |
| `docs.walkthrough.capabilities` | [windowed 打包后任何「打印异常」都等于人间蒸发](../pitfalls/071-windowed-crashlog-hooks.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/071-windowed-crashlog-hooks.md` |
| `docs.walkthrough.capabilities` | [打包期间不许改源码，否则版本号会在同一个构建里读到两个值](../pitfalls/074-freeze-source-during-build.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/074-freeze-source-during-build.md` |
| `docs.walkthrough.capabilities` | [读配置缓存不能只比 mtime，必须加 size 与工具路径](../pitfalls/075-inspect-cache-key.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/075-inspect-cache-key.md` |
| `docs.walkthrough.capabilities` | [新增配置字段必须同时改三处，漏掉 from_dict 就是续跑时参数悄悄变了](../pitfalls/076-new-config-field-three-places.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/076-new-config-field-three-places.md` |
| `docs.walkthrough.optimization-roadmap` | [架构结论必须由脚本量出来，第一个数字一定要怀疑](../pitfalls/041-architecture-metrics-first-number.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/041-architecture-metrics-first-number.md` |
| `docs.walkthrough.optimization-roadmap` | [耦合指标要按边集合读，不能只比计数大小](../pitfalls/043-coupling-read-edge-set.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/043-coupling-read-edge-set.md` |
| `docs.walkthrough.optimization-roadmap` | [文件太长不等于要拆分，先分清职责混乱还是历史兼容层](../pitfalls/070-file-length-not-split-signal.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/070-file-length-not-split-signal.md` |
| `docs.walkthrough.report-r2` | [ttk 深色主题必须先切 clam](../pitfalls/013-ttk-clam-theme-first.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/013-ttk-clam-theme-first.md` |
| `docs.walkthrough.report-r2` | [界面耗时操作一律后台线程 + 事件回主线程](../pitfalls/014-tkinter-background-thread-events.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/014-tkinter-background-thread-events.md` |
| `docs.walkthrough.report-r2` | [小图标不能靠等比缩放](../pitfalls/020-icon-scaling-per-size.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/020-icon-scaling-per-size.md` |
| `docs.walkthrough.report-r2` | [exe 图标与 Tk 窗口图标是两回事](../pitfalls/022-exe-vs-window-icon.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/022-exe-vs-window-icon.md` |
| `docs.walkthrough.report-r2` | [界面下拉别维护「显示值 / 实际值」两张表](../pitfalls/031-dropdown-single-source.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/031-dropdown-single-source.md` |
| `docs.walkthrough.report-r2` | [界面开关不通电是本项目最容易犯的 bug](../pitfalls/035-ui-switch-not-wired.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/035-ui-switch-not-wired.md` |
| `docs.walkthrough.report-r2` | [一直重启要把限次参数默认成不限，但不能删掉兜底](../pitfalls/039-unlimited-restart-defaults.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/039-unlimited-restart-defaults.md` |
| `docs.walkthrough.report-r2` | [动态增删的行必须由一处集中重排，不能拿列表长度当网格行号](../pitfalls/047-tkinter-dynamic-grid-rows.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/047-tkinter-dynamic-grid-rows.md` |
| `docs.walkthrough.report-r2` | [wrap=none 的 Text + 只有竖向滚动条会静默裁掉长行](../pitfalls/048-text-wrap-none-clips.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/048-text-wrap-none-clips.md` |
| `docs.walkthrough.report-r2` | [ttk image 元素不持有 Python 对象，PhotoImage 被 GC 就画不出来](../pitfalls/052-ttk-image-gc.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/052-ttk-image-gc.md` |
| `docs.walkthrough.report-r2` | [ttk 样式选项配了不生效也不报错](../pitfalls/053-ttk-style-options-silent.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/053-ttk-style-options-silent.md` |
| `docs.walkthrough.report-r2` | [clam 滚动条的粗细由 -arrowsize 决定](../pitfalls/054-clam-scrollbar-arrowsize.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/054-clam-scrollbar-arrowsize.md` |
| `docs.walkthrough.report-r2` | [重置一个对象只能有一份代码，手写清单一定会漏字段](../pitfalls/055-reset-single-source.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/055-reset-single-source.md` |
| `docs.walkthrough.report-r2` | [一个结果载荷被多处解释，必须写下谁优先](../pitfalls/058-payload-priority-rule.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/058-payload-priority-rule.md` |
| `docs.walkthrough.report-r2` | [tkinter after 心跳里任何异常都会让界面永久假死](../pitfalls/065-tkinter-after-heartbeat-finally.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/065-tkinter-after-heartbeat-finally.md` |
| `docs.walkthrough.report-r2` | [重读配置不能覆盖用户手选](../pitfalls/066-form-reload-preserve-edits.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/066-form-reload-preserve-edits.md` |
| `docs.walkthrough.report-r2` | [--ui=legacy 里的 legacy 指的是 v2 新界面](../pitfalls/067-ui-legacy-name-inverted.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/067-ui-legacy-name-inverted.md` |
| `docs.walkthrough.report-r2` | [界面列表控件必须在启动时从存档回填一次](../pitfalls/069-list-backfill-on-start.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/069-list-backfill-on-start.md` |
| `docs.walkthrough.report-r2` | [有 UI 有数据结构不等于功能接通，查开关变量有没有被置真](../pitfalls/077-ui-state-machine-wiring.md) | applies-to（反向：has-pitfall；来自 applies_to 字段） | `docs/pitfalls/077-ui-state-machine-wiring.md` |
