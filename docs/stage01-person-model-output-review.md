# 人物モデル制作アプリ 工程01：モデルデータ・画像出力の公式処理調査

## 原本検査
run 47106961250 https://github.com/wakazo1985/gazo/actions/runs/47106961250
16/16原本取得、8301 Git blob SHA-256、5338 Python AST解析、構文解析エラー0。ログから集計。CRM 4964e36a593070a3045eb0f300935a771ff5c172 (119 blob/45 Python)、Parts2Whole e21765559185eb58b57ce2aeb28d774604ebf3ec (81/36) 追加取得成功。構文解析は演算・依存・動作の合格ではない。

## 学習データと人物画像の共通処理候補
Diffusers v0.42.1 原本 commit 2a1433913c7044f34fa4767dd84b28bba0bb0ecf
https://github.com/huggingface/diffusers/blob/2a1433913c7044f34fa4767dd84b28bba0bb0ecf/examples/dreambooth/train_dreambooth_lora_sdxl.py
blob c5edb193ac57f947d16797e43841738450283395
- 41–45行: PEFT LoRA、safetensorsの読込保存を利用。
- 598行: push_to_hubはオプション、1089/2014行の分岐。個人データの外部送信は無効化し、実際のネットワーク遮断テストが必要。
- 1166–1204行: mixed precision、xformers、gradient checkpointing。
- 1278行と1968行: StableDiffusionXLPipeline.save_lora_weights による保存。
- 1860/1869行: accelerator.backward と optimizer.step。
- 1998行: pipeline.load_lora_weights(args.output_dir)。
- 2002–2003行: 学習後のvalidation_promptによる生成。保存済みLoRAを再利用する既存経路。
公式 https://github.com/huggingface/diffusers/blob/main/examples/dreambooth/README_sdxl.md では省メモリ設定で16GB未満のLoRA学習を説明。RTX5070Ti実測ではない。
https://huggingface.co/docs/diffusers/main/api/loaders/lora
https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/blob/main/LICENSE.md
SDXL + LoRAは人物データ出力・人物モデル画像生成の比較優先候補。LoRAは基盤モデルと組み合わせる差分データであり、単独の完全な生成モデルではない。基盤モデルの識別子・リビジョン・ハッシュ、出力重み・画像の対応情報が必要。顔・体型の精度、衣服からの分離、6面図整合性は未確認。画像の枚数・解像度・データ形式は正式確定前。

## 依存関係の衝突
CRM requirements.txt blob 8501f40d7ec31f64b3b6b77549fb2b7623f2d382: diffusers==0.24.0、transformers==4.27.1、open-clip-torch==2.7.0、einops==0.7.0、Pillow==10.1.0。公式READMEはtorch1.13.0+cu117。libs/sample.py は公式ImageDream/DDIMSamplerを利用。全パイプラインには3D用依存もある。6面画像生成のみの依存閉包は未確認。
Parts2Whole requirements.txt blob 0c341233f32d0ebcb45b3e8de8a5af1547411132: diffusers==0.25.0、transformers==4.32.0、torch==2.0.1、torchvision==0.15.2、onnxruntime-gpu==1.12.0、Pillow==9.5.0、einops==0.6.1、accelerate==0.22.0。
同一Python環境で上記の固定バージョンを同時に満たせない。Diffusers 0.42.1も別のバージョン。候補の採用後、環境分離または公式の互換版を調査する。今は変更・実装していない。
https://github.com/thu-ml/CRM/blob/4964e36a593070a3045eb0f300935a771ff5c172/requirements.txt
https://github.com/huanngzh/Parts2Whole/blob/e21765559185eb58b57ce2aeb28d774604ebf3ec/requirements.txt

## GPU・配布条件
https://developer.nvidia.com/blog/?p=95526 — Blackwell対応CUDA12.8。
https://pytorch.org/blog/pytorch-2-12-release-blog/ — PyTorch2.12の新GPU向けCUDA13.0以上推奨とWindowsドライバ条件。CRM/Parts2Wholeの旧torchをそのまま採用しない。具体的な組合せは02で検証。
https://huggingface.co/Zhengyi/CRM — 重みモデルカードMIT。
https://huggingface.co/huanngzh/Parts2Whole — 重みモデルカードApache-2.0。
https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/blob/main/LICENSE.md — SDXL CreativeML Open RAIL++-M、再配布時の条件と使用制限あり。
いずれも個別モデルカード確認に留まり、依存モデル全体の再配布許諾確認ではない。
https://huggingface.co/docs/huggingface_hub/en/package_reference/environment_variables — HF_HUB_OFFLINE=1はHubへのHTTP通信を抑止するがキャッシュ未取得なら失敗。ローカルファイル同梱・他のネットワーク経路の検査が必要。

## 判定
原本取得・静的索引・学習済みデータ保存と再読込の公式処理経路は確認済み。候補16原本の全コード意味解析、全依存の再配布条件、複数写真の体型統合、CRMの人体6面画像精度・現行GPU互換性は未完了。工程01は継続。人物アプリ実装・データ形式確定・独自AI演算追加は行っていない。