# 人物モデル制作 工程01：体型統合・部分写真学習
## 既存の検査証跡
run 47106961250: 16原本、8301 Git blob、5338 Python AST、エラー0。既存証跡を維持。

## 体型統合の公式実装候補と判定
- SMPLFitter https://github.com/isarandi/smplfitter / https://smplfitter.readthedocs.io/en/latest/howto.html
  src/smplfitter/pt/bodyfitter.py blob 9e4c0d684118fd07aba84795a4c89c0bea743357: 313–373行でvertex_weights、joint_weights、share_beta、shape_betas。公式APIで姿勢を別にした共有形状の推定と信頼度重み付けに対応。入力は対応する3D頂点・関節であり写真ではない。欠損時は全身の各部位に十分な頂点が必要。コードMIT。
- NLF https://github.com/isarandi/nlf README.md blob c0ff57986660e66fe30451d6a1ece821c3eefd00: 公開モデルは非商用研究用途。コードMITでも重みの許諾は別。
- SMPL https://smpl.is.tue.mpg.de/modellicense.html: 無償研究ライセンスでは第三者へのモデル再配布不可。https://smpl.is.tue.mpg.de/bodylicense.html のCC BY 4.0は形状blendshapeを含まないSMPL-Bodyのみ。形状推定用SMPLとは異なる。
- 2021 CVPR複数非拘束画像の確率的体型統合研究: 著者公式 https://akashsengupta1997.github.io/ の該当研究には論文・動画・ポスターのみ、コードリンクなし。別論文のコードを該当手法の公式実装として扱わない。
判定: SMPLFitter+NLF+通常のSMPLという構成は現在の完全同梱条件を満たせないため採用保留。未許諾の重みを配布しない。3Dメッシュ構築へ無断変更しない。複数写真の物理的な体型パラメータ統合は未解決。

## 2D人物追加学習：既存マスク付き損失
公式 https://github.com/kohya-ss/sd-scripts
- library/custom_train_functions.py blob ad3e69ffba0c482812681c485d999d9923e00045 487–503行: conditioning_imagesまたはalpha_masksを読み、損失マップサイズへarea補間し損失をマスクで重み付け。
- train_network.py blob 3cc08eb3fc51af7f9609a5b12e98a7b34b62e615 617–618行: masked_lossまたはalpha_masks条件で上記を呼ぶ。1030行でsave_weights。
- sdxl_train_network.py blob a924852e6ea586b643dd1838f500a30a91e31ea9: 59行でSDXL基盤ロード、166行で画像サンプル生成。
- LICENSE.md blob 56765e795c61de9b5941ba9d9c6379f0b7922203: Apache-2.0。
候補用途: 同意・利用権のある人物写真の観測可能な部位を対象に、見切れや背景の影響を減らす追加学習。マスク付き損失は体型の物理的統合・表情や衣服の厳密分離を保証せず、隠れた身体の復元として扱わない。マスク無し時は通常の損失へ戻るため欠損時の検査が必要。基盤モデルや依存のライセンス、16GB、学習出力とCの互換性を検証するまで採用未確定。
ci/upstream.jsonへsd-scriptsを追加 (commit c361b1b6915f409a2365b52fb631bf0751b4ccd7)。AI演算の変更・実装は行っていない。
## 残課題
体型統合の配布可能な既存実装、CRMの6面図人物再現性・現行GPU互換性、全採用候補の依存ライセンス・全コード意味解析。工程01未完了。