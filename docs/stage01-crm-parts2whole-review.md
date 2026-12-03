# 工程01 継続：6面図と混在写真の統合候補

## 要件（変更なし）
元写真の枚数・姿勢・表情・服装・見切れを強制しない。元写真の観測情報とAI補完を区別。人物の顔・体型・髪等の同一性を保持。正面・背面・左右・上下の正投影6面図を先に生成し、確認後に人物学習。3Dメッシュ構築・出力は不要。人物とポーズ・表情を分離。Windows/RTX5070Ti 16GB、日本語HTML、追加取得不要、公式コード優先。

## CRM（ECCV 2024）
公式 https://github.com/thu-ml/CRM
論文 https://arxiv.org/abs/2403.05034
重み https://huggingface.co/Zhengyi/CRM
原本の個別確認（blob SHA はSHA-256ではない）：
- imagedream/camera_utils.py (6fb352745d737d96b2652f80c23778058e81f6e6) 88–99行: get_camera_for_indexの仰角/方位角配列は [(0,0),(0,-90),(-90,0),(0,180),(0,90),(90,0)]。6面すべて定義。
- configs/nf7_v3_SNR_rd_size_stroke.yaml (760f41f2728a94114f674e2160a75a65a8a3a656): num_frames=7, camera_views=[1,2,3,4,5,0,0], ref_position=6, mode=pixel。参照枠を除いた出力順は左、下、背、右、上、正面。表示ラベルは公式設定に合わせて割り当てる。
- libs/sample.py (b51d5aa5717abe70e9473fa57e3e1312bd630b48) 10–60行: ImageDreamDiffusion、カメラ行列、DDIMSampler、既定256px。64–167行: 画像条件、カメラ、num_framesをまとめてサンプラーに渡しVAEで復号する。
- pipelines.py (8f528b0aec5385458b883bccc064f63d949f3bd5) 49–92行: stage1_sampleは単一画像入力で画像6枚を返し、参照位置を除く。133–140行: __call__は後段stage2_sampleも呼ぶ。既存TwoStagePipelineのコンストラクタは両モデルをロードするため、そのまま呼ぶと不要な後段のVRAMも消費する。第1段の公式モデル・サンプラーだけを呼べるか依存確認が必要。3Dメッシュ構築処理を採用しない。
- run.py (8e14be6e7c7cb1d314d1e82a23a6d250e79ce3b7) 126–159行: CRM.pth、ccm-diffusion.pth、pixel-diffusion.pthを取得し後段generate3dへ進む。標準run.pyはそのまま使用不可。
- LICENSE (8840910d3e0d809884ce88440d615cf493475272) MIT。モデルカードにもMIT表記。ImageDream/SD2.1等の派生元・付属モデルの条件は別途確認。
- README: Python3.9、torch1.13.0+cu117を指定。BlackwellのRTX5070Tiでの現行PyTorch互換性、第1段のみのVRAMピーク、再配布は未検証。
判定: 6面の方向定義、公式第1段、学習済み重みの公開を確認したため有力な検証候補。ただし256px、単一参照、物体中心の学習、人物同一性、真の正投影整合性、上下の実画像品質、16GB環境は未検証。6面の出力方向定義だけで生成品質を合格としない。推論も重み取得も未実施。

## Parts2Whole（TIP 2025）
公式 https://github.com/huanngzh/Parts2Whole
重み https://huggingface.co/huanngzh/Parts2Whole
README.md (4d430e80a913e428a6c657c65aa71effd551ffc5) 58–82行: appearance と mask を部位別キーで渡し、structure は densepose。顔、髪、衣服、靴などの異なる参考写真を組み合わせ可能。OpenPose版の重みは公開されていない。参照条件付けであり、人物固有の体型の学習や複数写真の体型推定の統合ではない。モデルカードはApache-2.0、SD1.5由来の条件や補助モデルの配布条件は別確認。多様な写真から全身参照画像を生成する比較候補。元画像に見えない身体形状を事実として扱わない。

## 現状
前回run 47090372193 の14原本、8101 blob、5257 Python AST、エラー0。今回の調査候補CRM・Parts2Wholeをci/upstream.jsonに追加（commit 4add464e1274b07cc88e1c70d05f3854674cd285）。追加原本CIは結果確認前。
6面図の技術候補は特定したが、採用・品質保証はしていない。複数写真の人物特徴・体型統合は未解決。全コード意味解析、依存と再配布、実機試験未完了。工程01未完了。独自AI演算および旧試作コードは追加していない。
