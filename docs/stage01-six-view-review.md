# 工程01 継続調査：指定6面図の実現性

## 変更しない要件
正面・背面・左右・上面・下面の正投影6面、人物の同一性、同一姿勢・比率、3Dメッシュの構築・出力不要、16GB、完全ローカル、追加ダウンロード不要。写真にない外見・体型は推定であり、学習素材の実測情報と混同しない。

## 公式資料と処理経路の確認
| 候補 | 確認内容 | 判定 |
|---|---|---|
| MV-Adapter | https://github.com/huanngzh/MV-Adapter/blob/main/README.md — 標準モデルは約14GB。任意視点モデルの重み欄は空。 https://mv-adapter.github.io/ — 公開例の仰角は0〜30度 | 標準6視点では上下を満たさない |
| MagicMan | https://github.com/thuhcsi/MagicMan — 512px・20視点23.5GB、24視点26.5GB（refinementあり）。公式学習済み重み公開、SMPL-X補助 | 公式構成は16GB超、要件適合未確認 |
| SV3D_p | https://github.com/Stability-AI/generative-models/blob/main/scripts/sampling/simple_video_sample.py — 21フレーム固定、elevations_degをpolarに変換、azimuthを最終フレーム基準で相対化しソート。RGBA切り抜きと576px入力、VAE decoding_t調整あり | 任意角度指定はあるが正投影・上下極点・人物同一性・16GB未証明 |
| NVS-Adapter | https://github.com/POSTECH-CVLab/nvsadapter — 4-queryモデル、角度リスト入力、SD2.1ベース、Objaverse学習。 https://github.com/kakaobrain/nvs-adapter/blob/main/LICENSE-MODEL — CreativeML Open RAIL++-M | 比較候補。上下極点・正投影・人物の再現・VRAM・重み入手可否は未証明。コード本文取得は今回失敗 |
| Stable Zero123 / ComfyUI | https://github.com/Comfy-Org/ComfyUI/blob/master/comfy_extras/nodes_stable3d.py — StableZero123_Conditioning は elevation/azimuth の両方を-180〜180で受け、CLIP画像特徴とカメラ埋め込み、VAE潜在を条件にする。 https://huggingface.co/stabilityai/stable-zero123 — 非商用研究ライセンス | 角度指定は可能だが正投影・6面同時整合性未証明、商用候補に確定しない |
| Qwen-Image-Edit-2511 Multiple Angles | https://huggingface.co/fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA — 仰角-30/0/30/60。 https://github.com/Comfy-Org/docs/blob/main/tutorials/image/qwen/qwen-image-edit-2511.mdx — 既存ワークフローあり | 上下90度非対応。独立画像生成による整合性未証明 |
| Qwen-Image-2.1 Multiple Angles | https://huggingface.co/akhaliq/Qwen-Image-2.1-Multiple-Angles-LoRA — モデルカード記載は0/30/60/90の4仰角 | 下面-90度なし。第三者LoRA、ライセンスと16GB未確認 |
| MetaView | https://github.com/KlingAIResearch/MetaView — Qwen-Image-EditとDepth Anything 3を使用、学習済み重み記載 | 16GB・正投影・上下極点・配布条件未確認。採用保留 |

## 判定
角度指定の受付と正投影画像の生成成功は異なる。現時点で全条件を満たす既存の学習済みモデルを確認できていない。上下の代わりに斜め画像を出力して成功扱いしない。3D方式へ無断変更しない。
既存の原本取得済み候補のうち、SV3D_pを比較対象として保持する。NVS-Adapterはコードと重みの取得条件を調べる候補。ComfyUIの既存ノードは演算を独自作成しないための参照候補。採用確定ではない。

## 検証条件案（工程02以降で数値閾値確定）
利用権のある成人のテスト素材、同一人物の検証用写真を別に保持。6方向の向き・投影・輪郭・姿勢・比率・視点間整合を評価し、不可視部の推定を明記。実際の観測写真と生成画像を区別して学習する。顔だけの素材で不可視体型の正解を断定しない。16GB実機でピークVRAMと処理時間を記録し、重みの再配布条件を確認。全条件の合格前に次工程の採用確定を行わない。

## 全コード調査の追加
commit f34f7991536251ed80b90961d9d09f0b48905091 にPython ASTによる全対象ソースのimport・定義・呼び出し一覧の収集を追加。静的索引であり、呼び出しの動的解決、演算の正しさ、ライセンス、実機動作は別途調査。CI結果は記録時点で未確認。

## NVS-Adapter 追加コード確認（GitHub原本）
- scripts/novel_view_sampling.py (blob dded124d41c4960c12bf73d8489bb105e77e08c2): カメラ角度をリストで受けるが、距離1.5固定、入力基準仰角0・方位0、出力256px既定。num_queryで割り切れる数を要求。
- sgm/data/single_image.py (blob d7a779448bcf1f68a1d23f675fa38d7319544ef7): Objaverse用FOV 49.1度固定の内部行列を生成。入力画像は正方形にリサイズ。元写真のカメラ推定を行わない。
- sgm/geometry.py (blob e18c1f3e63243d4ea80626f9ea7f82ad1e397c69): make_intrinsic_matrixは焦点距離と画角を使用し、get_raysは単一カメラ原点から画素別方向を算出する透視投影。make_view_matrixは固定up=[0,0,-1]を利用するため、上下極点ではforwardとupが平行となり外積が退化する（数学的判定。実機試験ではない）。
- requirements.txt (blob 28168193de0d37774ba3e68e7af5b924dfd08bb1): triton==2.0.0、pytorch-lightning==2.0.1、transformers==4.19.1等。Windows/Blackwell互換性未証明。
- LICENSE-CODE (blob 60fb86b757bdf96d327dd12012b2211ce1eb8d26): MIT。モデルは別ライセンス。
判定更新：NVS-Adapterの公式推論経路は厳密な正投影6面に不適合。透視投影を正投影に変更する独自改造は行わない。ソースの確認先 https://github.com/kakaobrain/nvs-adapter
