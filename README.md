# rhino-visualize-verify

`rhino-visualize-verify` 是一个面向已有 Rhino / Blender 固定视向的材质、光照和风格研究 Skill。它把“锁定几何与机位、只改变允许的外观变量、再检查真实输出”组织成可重复流程。

本仓库是期末 Agent Skill 提交版本。Skill 名称与目录名均为 `rhino-visualize-verify`。

## 提交信息

- Repository URL: `https://github.com/tongming1313/rhino-visualize-verify`
- Skill name: `rhino-visualize-verify`
- Author: 王子轩 / 1250038671
- Final Commit ID: 以 `main` 分支最新提交为准，并同步标记为 `final-submission` 标签

## 适用任务

- 从 Rhino `.3dm` 或 Blender `.blend` 生成固定机位 base PNG。
- 从已有 Rhino 固定视图、白模或材质图继续做材质、光照、天气或建筑线稿淡彩研究。
- 对真实 PNG 做尺寸、固定机位、轮廓、开洞、组件和场地关系检查。
- 对缺项、未确认剖切依据或不可用工具明确停止，不伪造结果。

不适用于新建模、工程计算、凭空补造未观察到的视角或改变原始模型的几何关系。

## Skill 位置

```text
.agents/skills/rhino-visualize-verify/SKILL.md
```

Skill 的描述、触发条件、固定机位建模锁、失败门和交付字段均位于该文件。`references/` 与 `scripts/` 是其实际引用的参考资料和辅助工具。

## 目录

```text
.agents/skills/rhino-visualize-verify/
examples/
  input/                  # 可公开复测的白模 PNG 与显式材质映射
  output/                 # 两次真实渲染
evidence/
  T1/ T2/                 # 实际模型检查与渲染报告
  comparison/             # 同机位轮廓叠合和差异图
  run-record.md           # 操作与验证记录
tests/
  test-log.md             # T1 / T2 / T3
```

## 输入与隐私边界

仓库只公开 Skill、从本人模型生成的公开白模 PNG、材质映射和渲染证据。

以下内容没有上传：

- 原始 `.3dm` 模型和 `.3dmbak` 备份；
- 完整课程项目、旧作业、PPTX、PDF 或缓存包；
- 浏览器数据、账号凭证、API Key、个人路径汇总；
- 与本次 Skill 测试无关的素材。

原始模型 SHA-256 为：

```text
8628EEF64D0D28DFDDBFDBA9B293202005413AB37AD586FE4976D6C6982E57
```

教师可用 `examples/input/` 的白模 PNG 复测图像输入路径。由于原始 `.3dm` 不上传，精确重放同一三维相机仍需要私密模型或同等去敏模型。

## 依赖

已验证环境：

- Windows；
- Blender `5.3.1`；
- Python `3.12`；
- Pillow；
- Rhino `8.20` 仅用于生成公开白模截图，不是每位复测者的必需项；
- 仓库内置 `rhino3dm` Python 运行时与 `import_3dm 0.0.18`，用于 `.3dm` 渲染。

图像生成脚本 `scripts/render.py` 是可选的付费/API 路线，需要本机设置 `OPENAI_API_KEY`。仓库不包含任何密钥；Clay 和已记录的 Scene 渲染不需要 API Key。

## 使用

将仓库放入 Codex 可发现的 Skills 路径后调用：

```text
$rhino-visualize-verify
```

示例请求：

```text
输入：examples/input/grand-stair-white-model-main.png
目标：保持固定机位和全部几何关系，只完成 14:00 冷光下的白模材质与环境补全
输出：examples/output/run-03.png
必须提供真实 PNG、工具执行记录、对比报告和 Pass / Fail / Unverifiable 判定
```

从 `.3dm` 生成固定视图：

```powershell
$py = "<python.exe>"
$skill = ".agents/skills/rhino-visualize-verify"

& $py "$skill/scripts/model_to_base.py" `
  --input "<private-model>.3dm" `
  --view Perspective `
  --width 2048 `
  --height 1536 `
  --mode clay `
  --output "work/render/base-perspective.png" `
  --reports "work/render/reports"
```

检查输出：

```powershell
& $py "$skill/scripts/compare_views.py" `
  "examples/output/run-01.png" `
  "examples/output/run-02.png" `
  --out-dir "work/comparison"
```

执行前请以 `SKILL.md` 的前置条件、证据门和验证清单为准。

## 本次真实输出

T1 固定机位 Clay：

![T1 Grand Stair clay](examples/output/run-01.png)

T2 同一机位 Scene、`MAT_Fallback` 与 14:00 软光：

![T2 Grand Stair scene](examples/output/run-02.png)

两张 PNG 均为 `2048 × 1536`，并由仓库内最终版 Skill 生成。T2 只验证“同一几何下的 Scene 光照与显式 fallback 赋值”，不声称已经完成语义化 PBR 贴图。

## 测试

完整记录见 [tests/test-log.md](tests/test-log.md)，实际命令和文件证据见 [evidence/run-record.md](evidence/run-record.md)。

概要：

- T1 正常：`.3dm` + 固定 Perspective 相机 → Clay PNG，PASS。
- T2 变化：同一模型与相机 → Scene、`MAT_Fallback`、14:00 软光，PASS with limitations。
- T3 边界：省略必需模型 → 明确报错并停止，未产生假输出，PASS。

## 已知限制

- 模型本身没有语义材质；T2 使用显式 `MAT_Fallback`，不得把结果描述为真实石材、玻璃或金属 PBR。
- `import_3dm` 不处理 `TextDot` 注释；本次渲染前已关闭注释导入，图像结构检查不依赖这些注释。
- 单张透视不能证明隐藏楼板、墙厚、净高、基础或剖切轮廓；这些项目仍为 `Unverifiable`。
- 输出是视觉表现研究，不是尺寸验证后的 Rhino 模型。
- 波浪看台的 `14h-enriched` 是 opt-in 的专用预设，不用于本仓库的 Grand Stair 测试。

## 第三方来源与许可

- OpenAI renderer / prompt framework 参考 `dakhlallah/arch-render`，MIT；许可见 `LICENSE-ARCH-RENDER.txt`。
- Blender `import_3dm` 0.0.18 来自 `jesterKing/import_3dm`，MIT；许可见 `assets/rhino/import_3dm-LICENSE.txt`。
- `rhino3dm 8.35.0` 与 `8.17.0` 的许可证随包保存在各自 `dist-info/LICENSE`。
- 未复制或重命名他人的现成 Skill 作为本人成果。
