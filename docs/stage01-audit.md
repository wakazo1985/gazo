# 工程01 調査記録 2026-12-03

判定：原本収集・Git blobハッシュ検査は合格。工程01全体は未完了。原本収集と実装適合性の確認を区別する。

## 原本取得結果
run 47088220441 (https://github.com/wakazo1985/gazo/actions/runs/47088220441)
artifact 15709707308 / SHA-256 876a9f76a9dd893733eceeea8c690dfe938a9d6cd6a343c4fd5eacc1e20766fb
summary.json を確認した。
| 原本 | コミット | ファイル数 |
|---|---|---:|
| huggingface/diffusers | 2a1433913c7044f34fa4767dd84b28bba0bb0ecf | 2985 |
| facebookresearch/sam-3d-body | b5c765a0d89d789985e186d396315e7590887b94 | 105 |
| facebookresearch/MHR | 137525d1f27011afe65e475b9b3071518d43f954 | 111 |
| pengHTYX/PSHuman | f2a635126dca3bf0526b4a08723cb84a79b57cab | 260 |
| xxlong0/Wonder3D | d894f827aa8c2917761a0dad3ab40df74c7a5b24 | 134 |
| facebookresearch/pippo | 6f80b22f32f58f7ae08f7b20a4901a3c66809368 | 33 |
| Boese0601/MagicDance | 取得失敗（git clone exit 128） | 0 |
合計3628ファイル。初回ハッシュはWindows作業ツリーのバイト列であり、Git blobとの同一性は未確認。失敗ログは原因の詳細を出力していなかったため、exit 128の根本原因は未確定。

## 機能別確認（原本README・LICENSE・ファイル一覧、公式公開資料）
- Diffusers: examples/dreambooth/train_dreambooth_lora.py が人物追加学習の候補。公式の一部DreamBooth設定では16GBで学習可能。対象モデルによって必要容量は異なる。顔・体型の維持、衣服分離、6面整合性はLoRAだけで保証されない。コードApache-2.0、使用する基盤モデル・重みは別途確認。https://huggingface.co/docs/diffusers/en/training/dreambooth
- SAM 3D Body: demo.py、sam_3d_body/build_models.py、sam_3d_body/sam_3d_body_estimator.py、sam_3d_body/models/heads/mhr_head.py。姿勢・身体形状係数の補助候補。モデルアクセスに申請が必要。SAM Licenseの再配布条件と付随モデルのライセンス確認が必要。服の下の実形状を保証しない。最終的な3Dメッシュ生成は不要。https://github.com/facebookresearch/sam-3d-body
- MHR: mhr/mhr.py、mhr/_model.py、mhr/face_expression.py。人体のパラメータ表現であり、写真からの特徴学習器ではない。必要性を02で判断する。コードApache-2.0。https://github.com/facebookresearch/MHR
- PSHuman: 公式READMEで768解像度に40GB超のVRAMを要求。旧3D方式のため本採用対象外。https://github.com/pengHTYX/PSHuman
- Wonder3D: test_mvdiffusion_seq.py、mvdiffusion/pipelines/pipeline_mvdiffusion_image.py、configs/mvdiffusion-joint-ortho-6views.yaml。固定視点であり上面・下面を含む正投影6面ではない。コードMIT。重みの条件は別途確認。https://github.com/xxlong0/Wonder3D
- Pippo: train.py、latent_diffusion/models/pippo.py、latent_diffusion/models/dit.py、scripts/pippo/reprojection_error.py。公開原本は学習済み重みなし。フルサイズ学習はA100 80GBで検証、T4 16GBは128解像度のtinyサンプルのみ。torch 2.4.0、triton 3.0.0等を指定。CC BY-NC 4.0。完成アプリの生成エンジンとして採用不可（現公開物のままでは高品質推論不可）。https://github.com/facebookresearch/pippo
- MagicDance: test_any_image_pose.py、train_tiktok.py、model_lib/ControlNet が公式公開ページの候補経路。Stable Diffusion 1.5、専用Appearance Control、ControlNet等を使用。USC research licenseと公式READMEに記載。原本再取得済み。USCライセンスは教育・研究・非営利用途の許諾で、商用には別途許諾が必要。重みの再配布許諾未確認。採用保留。https://github.com/Boese0601/MagicDance

## 代替候補（採用未確定）
- MV-Adapter: 公式学習済み重みあり、画像から多視点生成のVRAM目安約14GB。標準6視点は正面、右斜め、右、背面、左、左斜めで上・下は含まない。任意視点対応の重みがREADMEで未掲載。指定6面の代替として未合格。https://github.com/huanngzh/MV-Adapter/issues/42
- SV3D_p: 指定カメラ軌道で多視点を生成する候補。物体中心の学習で、人体の上下正投影・同一性・16GB動作・ライセンス未確認。https://huggingface.co/stabilityai/sv3d
- DWPose: 全身・手・顔の特徴点推定。コードApache-2.0。ポーズ・表情の保存用補助候補。推定器自体は人物別学習器ではない。https://github.com/IDEA-Research/DWPose
- Depth Anything V2 Small: 相対深度補助。SmallはApache-2.0、上位版には非商用条件。単眼推定は実測ではない。https://github.com/DepthAnything/Depth-Anything-V2

## 検査コード修正
8016be4fac7524f2196097e856d4df44987ae6ee: git clone --no-checkout と git ls-tree / cat-file --batch で原本blobをハッシュ化し、cloneのstderrと各原本の結果をログ出力。Git LFSとsubmodule実体は別途確認。未検証を成功扱いしない。
7fb4bfc870ba9ddc1d525ec1a69f5b5d19fbd2c1: 代替4原本を調査対象に追加。既存失敗原本を削除して成功に見せる処理は行っていない。
再実行 run 47088908940 と追加候補を含む run 47088964753 は両方成功。

## 未解決事項
1. MagicDanceの原本取得エラーは再実行で解消。旧ログにstderrがないため根本原因は未確定。
2. 取得済みの全候補から採用候補を絞り、ソース内容・依存関係を精査。
3. 指定6方向（上下含む正投影）を満たす学習済み生成器の選定・検証。既存モデルを独立生成で代用して合格扱いしない。
4. 採用候補の実際の呼び出し経路、依存ライブラリ、配布対象の全ファイル・モデル重みのライセンス確認。全行レビューは未完了。
5. 写真に存在しない体型・顔情報は推定であり、生成6面図からの追加学習による誤差増幅を検証する必要がある。
6. RTX 5070 Ti 16GB実測、オフライン配布条件。
工程01は完了扱いしない。HTML/学習/画像生成の本実装は未着手。

## 再検査確定記録
run 47088964753: https://github.com/wakazo1985/gazo/actions/runs/47088964753
artifact 15708184284: SHA-256 a8d448f360c48e6dca21b5d3ea4441abeb859237d7d5e7ee0841e8186df7c780
ZIPを取得してSHA-256一致、ZIP CRC検査異常なし、summary.jsonを確認。
全11原本・7424 Git blobのSHA-256記録成功。全リポジトリのsubmodule一覧は空。LFS実データ・重みの取得は未確認。
| 原本 | コミット | Git blob数 |
|---|---|---:|
| Diffusers | 2a1433913c7044f34fa4767dd84b28bba0bb0ecf | 2989 |
| SAM 3D Body | b5c765a0d89d789985e186d396315e7590887b94 | 105 |
| MHR | 137525d1f27011afe65e475b9b3071518d43f954 | 111 |
| PSHuman | f2a635126dca3bf0526b4a08723cb84a79b57cab | 260 |
| Wonder3D | d894f827aa8c2917761a0dad3ab40df74c7a5b24 | 134 |
| Pippo | 6f80b22f32f58f7ae08f7b20a4901a3c66809368 | 33 |
| MagicDance | a515a1f4a5fceb9abb3d2cabbc48958ba249e560 | 786 |
| MV-Adapter | 4277e0018232bac82bb2c103caf0893cedb711be | 104 |
| DWPose | 3dca5db79d9f9ffdd378753ddf6ec66535aace88 | 2683 |
| Depth Anything V2 | a561b849ebae10a6f5ef49e26c83cbbcd36c71bf | 74 |
| Stability generative-models | e8cd657656fa5d61688191730d0e03242bf4ed44 | 145 |

再取得したライセンス原本: MagicDanceはUSC研究ライセンス、MV-AdapterコードはApache-2.0、Stability generative-modelsコードはMIT。重みとベースモデルの許諾は別。
原本取得の合格は全コードの内容・AI機能・GPU動作の合格を意味しない。
