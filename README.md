# 穿过逆流 · EMBER

WindpostCanvas 为 BB-0030/2730 制作的单件动画试作。红色警灯亮起，右腿受伤的蓝衣驾驶员坐在急救箱边。红衣工程师回头、下蹲，双手托稳同伴的腿，背起她穿过拥挤的通道。人群向两端奔跑，舷窗外能看到蓝色星球。两人赶到尽头，医务舱的门打开了。

在 07_output/EMBER.mp4 看全片。时长 30 秒，分辨率 1280 × 720，24 帧每秒，画面叙事，无声。第 1、181、361、541 帧切换机位。每镜持续 180 帧，逐帧文件使用全片帧号。08_preview 内每个镜头有首中尾联系表、中帧原图和 7.5 秒的小样。

## 打开和修改

1. 用 Blender 4.5.18 LTS 打开 01_project/EMBER.blend。可保持禁用脚本自动执行。主场景使用米制，单位比例 1。切换到相机视图，按空格播放时间轴。材质使用 Shader to RGB 节点，查看完整明暗色块请选择 EEVEE 渲染预览。
2. 在 01 LEADS 中选 RIG_SUN（工程师）和 RIG_TIDE（驾驶员），各有 15 根骨骼。人物采用分段骨骼父级绑定。可在姿态模式调整躯干、四肢和头部，在物体模式单独修改头盔、护腿和表情。
3. 第 1 帧同伴坐着，第 159 帧工程师蹲到最低处附近，第 219 帧站起来，之后向医务舱移动约 19.66 米。从第 157 帧起，驾驶员双手扶在工程师两肩，工程师双手分别托住同伴两腿。修改接触段时请同时调整这四个位置，无运行时 IK 依赖。可对照第 120、159、219 和 480 帧。
4. 02 EXTRAS 中 26 名过路人独立分组。以 EX01 为例，选 EX01 TRAVEL 后可改行进路线，向下展开可改四肢和转头动作。03 SET 里有急救箱和医务舱，Care | door 1 和 Care | door -1 控制门页。04 SHELL 为走廊与舷窗结构，05 MOTION 包含行星、卫星和两位主角的地面投影。
5. 07 SHOTS 有四台相机，位移、旋转和焦距均可修改。切点由时间轴标记绑定，无另行剪辑的转场。F12 渲染当前帧。选第 90、270、450、630 帧时可与相应的 match 图对照。渲染设置为 EEVEE 8 采样、Standard、RGB 16 位 PNG。默认保存路径为 //../04_render/SH01/####。若从界面批量渲染，请按 shotlist.csv 中的每段起止帧切换到对应 SHxx 目录。

## 校验及重建

在项目根目录执行。只测源工程时省去最后的 -- images。执行时读取已保存的动画与分镜，退出后不保存改动。

```
blender -b --factory-startup --disable-autoexec 01_project/EMBER.blend --python-exit-code 13 --python 01_project/verify.py -- images
```

完整包应有 13 项 PASS 和 VERIFIED EMBER。从第 157 帧到第 720 帧，双手扶肩与双手托腿各有 1128 条位置记录。另测两人头部中心投影、关节速度与间距、肢段长度、鞋底高度、群演经过和舱门打开。位置核对采用绑定参考点。前景中的人跑过时会短暂遮挡主角，仍需目视检查手指、衣料与画面。将 images 分别替换为 test-short、test-format、test-cut、test-grip、test-hold、test-crowd 和 test-door，可在内存中模拟截短时间轴、降为 8 位、删除切镜、移动扶肩点、移动托腿点、清除一名群演与一扇舱门的动作。对应检查 01、02、04、06、07、11 和 12 应中断，退出码 13。

要在副本按分镜重渲和重新编码，可用以下命令。重渲会覆盖原帧，重编码会覆盖成片和预览。第二步另需 Python 3 及含 libx264 的 FFmpeg 7.1。打开源文件和单帧渲染无需这两项。

```
blender -b --factory-startup --disable-autoexec 01_project/EMBER.blend --python-exit-code 13 --python 01_project/render.py -- 1 720
python 05_edit/encode.py ffmpeg
```

原包摘要见 SHA256SUMS.txt，执行记录见 CHECKS.txt。硬件、显卡驱动和软件版本不同，边缘采样等处可能略有差别。RIGHTS.md、CONTRACT-INDEX.md 与 manifest.json 分别列出创作来源及授权、附件对照和文件明细。
