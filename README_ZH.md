# PJ3：带轻量记忆模块的风险感知多智能体提示词优化系统

这是我们的 `Agent + Computer Graphics` 课程项目。  
项目目标不是训练一个新的图像模型，而是设计一套`更可控`的文生图工作流，专门处理那些`语义上容易出错`的 prompt。

代码链接：[https://github.com/hmmm42/cg-pj3-risk-aware-memory-2026](https://github.com/hmmm42/cg-pj3-risk-aware-memory-2026)

一句话概括：

`原始 prompt -> 风险解析 -> 记忆召回 -> 提示词改写 -> 图像生成 -> 和 baseline 对比`

## 这个项目到底在做什么

我们要解决的不是“图生成不出来”，而是“图虽然生成出来了，但语义容易错”。

典型问题包括：

- 一个 prompt 里有多个主体，主体容易混在一起
- 颜色、配件、动作会绑错对象
- 空间关系不清楚
- 关键物体会变得模糊、抽象，甚至消失
- 室内外边界容易错，比如雨跑进室内
- 有些场景存在真实性问题，比如月球场景里地球被画得过大

所以我们做的不是直接把 prompt 丢给图像模型，而是先用几个 Agent 对 prompt 做分析和优化，再去出图。

## 系统做了哪些模块

当前实现包含：

- `ParserAgent`
  负责分析 prompt，并识别这条 prompt 容易出现哪些失败模式

- `MemoryAgent`
  负责从轻量记忆库中召回以前成功的修正规则

- `RewriterAgent`
  负责把原始 prompt 改写成带有定向约束的 risk-aware prompt

- `GeneratorAgent`
  负责通过可切换的图像 provider 生成图片，最终实验后端为火山方舟 Seedream

- `EvaluatorAgent`
  负责做启发式整理；最终结论仍然以人工评测为准

## 项目目前完成到了什么程度

已经完成的部分：

- `risk-aware` 核心流程已经实现
- 轻量记忆模块已经实现
- 主实验 `12 x 2` 已经跑完
- 记忆模块的小规模验证已经完成
- 中英文最终报告已经整理好
- 最终答辩 PPT 已经做成 `.pptx`

主实验结果：

- `Risk-aware + memory preferred: 9`
- `Baseline preferred: 3`

这个结果说明：

- 我们的方法不是“在所有 prompt 上都更强”
- 它更适合处理“语义风险高”的 prompt
- 轻量记忆模块在正确命中历史相似问题时是有帮助的

## 项目结构

```text
PJ3/
|- src/                             # 核心代码
|  |- main.py                       # 项目入口
|  |- config.py                     # 路径和运行配置
|  `- agents/
|     |- base.py                    # 公共数据结构
|     |- parser.py                  # prompt 解析 + 风险识别
|     |- memory.py                  # 轻量记忆召回
|     |- rewriter.py                # risk-aware prompt 改写
|     |- generator.py               # 可切换 provider 的图像生成
|     `- evaluator.py               # 启发式评分 / 结果整理
|
|- data/                            # 输入数据和记忆库
|  |- prompts.json                  # 正式 12 条测试 prompt
|  |- prompts_memory_subset.json    # 6 条记忆验证子集
|  |- prompts_fix_subset.json       # 4 条修复后复查子集
|  `- strategy_memory.json          # 轻量记忆库
|
|- results/                         # 所有实验输出
|  |- final_12x2/                   # 最重要：主实验
|  |- memory_subset_6x2/            # 记忆模块跟进验证
|  |- fix_subset_4x2_v2/            # 修复后小规模复查
|  |- p02_fix_v3/                   # p02 单独修复验证
|  `- ...                           # 其他 smoke test / pilot / debug 结果
|
|- report/                          # 报告材料
|  |- REPORT_FINAL_EN.md            # 最终英文报告
|  |- REPORT_FINAL_ZH.md            # 最终中文报告
|  |- SHOWCASE_SELECTION.md         # 推荐展示案例
|  `- SUBMISSION_CHECKLIST.md       # 提交前检查清单
|
|- deliverables/
|  |- REPORT_FINAL_EN.pdf
|  `- PJ3_RiskAware_Memory_Final_Ark.pptx
|
|- Project3说明_2026.pptx           # 老师给的项目要求课件
|- README.md                        # 英文版 README
`- README_ZH.md                     # 中文版 README
```

## 最重要的文件有哪些

- 项目入口：
  [main.py](src/main.py)

- 风险识别：
  [parser.py](src/agents/parser.py)

- 记忆模块：
  [memory.py](src/agents/memory.py)

- 提示词改写：
  [rewriter.py](src/agents/rewriter.py)

- 正式测试集：
  [prompts.json](data/prompts.json)

- 记忆库：
  [strategy_memory.json](data/strategy_memory.json)

- 主实验结果：
  `results/final_12x2_memory_current`

- 最终英文报告：
  [REPORT_FINAL_EN.md](report/REPORT_FINAL_EN.md)

- 最终 PPT：
  [PJ3_RiskAware_Memory_Final_Ark.pptx](deliverables/PJ3_RiskAware_Memory_Final_Ark.pptx)

## 整个代码流程怎么跑

### 1. 解析 prompt

`parser.py` 会分析 prompt，并给它打上风险标签，比如：

- `multi_subject_confusion`
- `attribute_binding_error`
- `interaction_object_ambiguity`
- `spatial_relation_ambiguity`
- `celestial_scale_realism_error`
- `indoor_outdoor_boundary_ambiguity`
- `style_content_conflict`

### 2. 召回历史修正规则

`memory.py` 会去 [strategy_memory.json](data/strategy_memory.json) 里找有没有类似的历史问题。

比如目前的记忆类型包括：

- 室内雨景时，雨应该留在窗外
- 月球场景里，地球不要大得离谱
- 下棋时棋盘要保持实体棋盘，而不是发光全息面板
- 雨伞、灯笼、书本等关键物体要清晰且归属正确

### 3. 改写 prompt

`rewriter.py` 会保留原始 prompt 作为 baseline，同时生成一个带定向约束的 risk-aware prompt。

### 4. 生成图片

`generator.py` 调用当前选择的图像 provider 生成图片，并保存图片和原始响应结果。

### 5. 评测

`evaluator.py` 做启发式整理，但最终判断主要看人工评测表 `manual_review.csv`。

## 怎么运行项目

### 1. 设置 API Key

如果要真实出图，需要先设置：

```powershell
$env:ARK_API_KEY="your_ark_api_key_here"
```

最终实验后端：

```powershell
$env:PJ3_IMAGE_PROVIDER="ark"
$env:ARK_IMAGE_MODEL="doubao-seedream-5-0-260128"
$env:PJ3_IMAGE_SIZE="2048x2048"
```

默认 provider 已经是 `ark`，对应火山方舟 Seedream。真实出图会在 provider 未配置或图像接口失败时直接报错，不会静默写入 mock 结果。只有显式传入 `--allow-mock-generation` 时才允许离线 mock。

最终实验前先检查 provider 配置：

```powershell
python src\main.py --check-provider
```

注意：`--check-provider` 只检查 key 与 provider 配置。最终实验前还需要确认火山方舟控制台已经开通所选 Seedream 模型服务。

### 2. 跑单条 prompt

```powershell
python src\main.py --prompt "A red fox reading a book in a rainy cafe, watercolor illustration"
```

### 3. 预览最终实验计划

```powershell
python src\main.py --image-provider ark --prompt-file data\prompts.json --max-variants 2 --dry-run --run-name final_12x2_memory_current_dryrun
```

### 4. 跑一个小规模真实测试

```powershell
python src\main.py --image-provider ark --prompt-file data\prompts.json --limit 4 --max-variants 2 --run-name pilot_4x2_memory_current
```

### 5. 跑完整 memory-current 实验

```powershell
python src\main.py --image-provider ark --prompt-file data\prompts.json --max-variants 2 --run-name final_12x2_memory_current
```

## 最关键的实验结果目录

### 1. 主实验

- `results/final_12x2_memory_current`

这是最重要的结果目录。  
里面有完整 12 条 prompt 的 baseline / risk-aware 对比和人工评测表。

### 2. 记忆模块小规模验证

- [memory_subset_6x2](results/memory_subset_6x2)

这是轻量记忆模块的跟进验证实验。

### 3. 修复后复查

- [fix_subset_4x2_v2](results/fix_subset_4x2_v2)

这是修正 parser / rewriter 实现问题后的复查实验。

### 4. 重点案例最终修复

- [p02_fix_v3](D:\academy\junior\spring\computer graphics\pj\PJ3\results\p02_fix_v3)

这是月球下棋样例的最终定向修复验证。

## 报告和提交文件在哪里

最终报告相关：

- 英文版：
  [REPORT_FINAL_EN.md](D:\academy\junior\spring\computer graphics\pj\PJ3\report\REPORT_FINAL_EN.md)

- 中文版：
  [REPORT_FINAL_ZH.md](D:\academy\junior\spring\computer graphics\pj\PJ3\report\REPORT_FINAL_ZH.md)

- 展示案例说明：
  [SHOWCASE_SELECTION.md](D:\academy\junior\spring\computer graphics\pj\PJ3\report\SHOWCASE_SELECTION.md)

- 提交检查清单：
  [SUBMISSION_CHECKLIST.md](D:\academy\junior\spring\computer graphics\pj\PJ3\report\SUBMISSION_CHECKLIST.md)

最终答辩 PPT：

- [PJ3_RiskAware_Memory_Final_Ark.pptx](deliverables/PJ3_RiskAware_Memory_Final_Ark.pptx)
