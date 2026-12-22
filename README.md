# 高松灯企鹅（臭企鹅）· 网页可用 GLB 模型

![preview](previews/idle.png)

把 GMod 工坊模型 **「[BanG Dream!] Takamatsu Tomori Penguin (PM, NPC)」**（创意工坊 ID `3661868512`）转换成网页可直接用的 glTF 二进制模型（GLB），适合 three.js / Babylon.js / Godot 等。

> 这个版本是「没脖子」改造版：头部整体下移 3.5cm、身体脖子区域压扁，企鹅头直接坐在身上。

## 规格

| 项目 | 内容 |
|---|---|
| 文件 | `tomori_penguin.glb`（约 4.4 MB） |
| 骨骼 | 73 根（ValveBiped 骨架，含手指/头发/耳坠骨） |
| 贴图 | 4 张 PNG 内嵌（body / face / hair / eyes） |
| 材质 | 6 个（`body` `body_alphatest` `acce` `face` `eyes` `hair`；带透明通道的三个已设 `alphaMode: MASK`） |
| 动画 | 12 个（见下） |
| 形态键 | 36 个（脸与眼睛两个图元各一套，名字相同） |

### 动画（时长）

| 名称 | 时长 | 名称 | 时长 |
|---|---|---|---|
| `idle_01` | 9.30s | `walk` | 1.00s |
| `idle_02` | 5.00s | `run` | 0.60s |
| `idle_angry` | 2.00s | `jump` | 1.83s |
| `idle_scared` | 2.63s | `sit` | 0.03s（站姿） |
| `wave` | 3.67s | `bow` | 3.33s |
| `salute` | 3.33s | `agree` | 3.33s |

### 表情形态键（morph targets）

`blink` `blink_smile` `eye_blink_left` `eye_blink_right` `eye_curious` `eye_sad` `eye_serious` `eye_serious_1` `eye_tired` `eye_tired_1` `mouth_a` `mouth_e` `mouth_grin` `mouth_grin_1` `mouth_happy` `mouth_happy_1` `mouth_i` `mouth_i_1` `mouth_o` `mouth_sad` `mouth_smile` `mouth_tongue_out` `mouth_u` `mouth_worried` `eyebrow_disappointed` `eyebrow_lower` `eyebrow_raise` `eyebrow_raise_1` `eyebrow_sad` `eyebrow_shaken` `eyebrow_worried` `eye_up` `eye_down` `eye_left` `eye_right` `eye_goofy`

![expressions](previews/expressions.png)

> 模型脸和眼睛是同一个 mesh 的两个 primitive（两个 THREE.SkinnedMesh），设置形态键时要一起设。

## three.js 用法

```js
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const gltf = await new GLTFLoader().loadAsync('tomori_penguin.glb');
scene.add(gltf.scene);
gltf.scene.traverse(o => {
  if (o.isSkinnedMesh) o.frustumCulled = false;
});

const mixer = new THREE.AnimationMixer(gltf.scene);
const clips = Object.fromEntries(gltf.animations.map(c => [c.name, c]));
mixer.clipAction(clips.idle_01).play();

// 表情：要找 morphTargetDictionary 非空的 mesh
const faces = [];
gltf.scene.traverse(o => { if (o.isMesh && o.morphTargetDictionary) faces.push(o); });
function setMorph(name, v) {
  for (const m of faces) {
    const i = m.morphTargetDictionary[name];
    if (i !== undefined) m.morphTargetInfluences[i] = v;
  }
}
setMorph('blink', 1);      // 闭眼
setMorph('mouth_smile', 1); // 微笑
```

## 转换做了什么

1. 用 Blender + [SourceIO](https://github.com/REDxEYE/SourceIO) 6.1.0 导入 GMod 的 `tomori_penguin_pm.mdl`（含 1562 个动画槽位）。
2. 该模型的原始 HL2 动画按标准人形骨架制作，直接播放会把企鹅拉长；导入时把模型自带的 `d.a_proportions` 校正动作叠加到所有动画上（脚本 `tools/import_fixed.py`）。
3. 挑出 12 个常用动画，各拆成独立 action（脚本 `tools/build_glb.py`）。
4. 去掉 Source 引擎用的反壳描边（glTF 材质不支持前置剔除描边），压扁身体脖子区域、头部网格与头骨整体下移 3.5cm（脚本 `tools/no_neck.py`）。
5. 导出 GLB 并把 `face` / `eyes` / `body_alphatest` 三个材质改成 `alphaMode: MASK`（alphaCutoff 0.5）。
6. 全文件检查：无外部 `uri` 引用，内嵌 PNG 无 tEXt/iTXt/eXIf 元数据，无本地路径或个人信息。

脚本里的 `E:/...` 是本机制作时的路径示例，换机器要按实际路径改。
`tools/` 里的转换脚本以 MIT 许可提供，见 `tools/LICENSE`。

## 来源与版权说明

- 原始模型来自 Steam 创意工坊物品：**[BanG Dream!] Takamatsu Tomori Penguin (PM, NPC)**，ID `3661868512`
  https://steamcommunity.com/sharedfiles/filedetails/?id=3661868512
- 角色「高松灯」与「BanG Dream! / MyGO!!!!!」相关权利归企划方所有；企鹅造型二创属于原工坊模型作者。工坊页面未标注开放许可。
- 本仓库只提供**格式转换**（GMod mdl → GLB）与比例微调，**不是**原作者发布的官方模型；版权仍归原作者及权利方。
- 请勿商用。如果原作者或权利方要求，会立刻下架。
- 动画数据来自模型自带及 GMod 内置的人形动画（`f_anm.mdl`）。
