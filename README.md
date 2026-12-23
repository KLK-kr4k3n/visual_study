# Visual Study

**技术内容的视觉编排**　·　[开始阅读](skills/visual-study/references/study.md)　/　[使用 Skill](skills/visual-study/SKILL.md)　/　[查看观察记录](skills/visual-study/references/evidence.md)

同一张界面什么时候该完整展示，什么时候只留一行，什么时候可以化成一个符号？这个项目从 Apple Developer 的技术演示画面出发，研究如何在 Figma、Web 和平面版式里讲清楚一段代码、一张界面或一组关系。

![一段录音对应两份记录，最后进入同一个档案。](skills/visual-study/assets/plates/flow.png)

上图把两份资料放进同一个外壳，箭头只接外壳。把问题换成「录音的标题来自哪一行」，就可以收掉箭头和整张框架图，只留下代码中的字符串和结果中的同名记录。

![片段代码与结果预览通过相同内容建立对应。](skills/visual-study/assets/plates/code.png)

## 按问题阅读

|想解决的问题|从这里开始|
|---|---|
|选择整窗、局部、对象还是符号，如何安排主次和比较|[视觉编排](skills/visual-study/references/study.md)|
|文字为什么看着偏，嵌套圆角、溢色、投影和磨砂怎么调|[尺度与材质](skills/visual-study/references/relations.md)|
|分支如何布线，代码怎样高亮，图表该留多少刻度|[构图方法](skills/visual-study/references/compositions.md)|
|如何迁移到 Figma、Web 和平面成品，如何检查|[媒介与验收](skills/visual-study/references/delivery.md)|
|哪些是画面事实，哪些是推断，公开指南支持什么|[样本、测量与反例](skills/visual-study/references/evidence.md)|

![同一背景，不同模糊程度。中间保留色带，同时让前层文字更清楚。](skills/visual-study/assets/plates/frost.png)

## 用在下一次设计里

把 [skills/visual-study](skills/visual-study/) 整个目录放入技能目录，例如 `~/.codex/skills/visual-study/`。可单独使用，也可接入 [Relative Typography](https://github.com/KLK-kr4k3n/relative-typography-skill) 的中英阅读尺度。

```text
用 $visual-study 编排这段代码和预览。先找出读者需要看清的变化，
保留必要上下文。沿用当前项目的视觉语言，检查换成长标题后还能否看清对应关系。
```

[原创线稿](skills/visual-study/assets/glyphs.svg)、[静态样张](skills/visual-study/assets/plates/)与[比例示例](skills/visual-study/assets/relations.json)均可替换。项目不指定色板，不规定产品交互、导航或状态逻辑。尺寸示例服从实际字面、容器与观看距离。

## 维护

新增规则时附上一组可见现象、适用条件、反例和迁移后的样张。先验证换一种内容是否成立，再考虑改动默认比例。只变某一张示例的外观，不必改动通用规则。保留旧样本编号以便比对。

比例输入改变后，在仓库根目录运行以下命令。Python 3.9 及以上，仅用标准库。

```bash
python3 skills/visual-study/scripts/resolve.py --css > skills/visual-study/assets/relations.css
python3 -m unittest discover -s tests -v
```

测试覆盖几何、局部容量、分栏和资源一致性。视觉效果仍需在目标尺寸复查。

## 来源与许可

本项目是独立研究。Apple 的 [Layout](https://developer.apple.com/design/human-interface-guidelines/layout)、[Materials](https://developer.apple.com/design/human-interface-guidelines/materials)、[Charts](https://developer.apple.com/design/human-interface-guidelines/charts) 等资料用于交叉核对设计原则。这里的推导与演算示例由本项目提出，不代表 Apple 内部规范。

原创文档、线稿、示例与代码按 [MIT](LICENSE) 开源。未收录原视频、截图、第三方字体或专有符号文件。
