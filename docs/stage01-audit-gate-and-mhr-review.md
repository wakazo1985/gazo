# 工程01：原本検査ゲート修正・MHR再確認
## CI
c361b1b6915f409a2365b52fb631bf0751b4ccd7 のpush runは取得できず。原因は未確定。既存workflowはpush pathsにci/upstream.jsonを含み、workflow_dispatchも設定済み。現在のGitHub接続には新規workflow dispatch操作がない。
ci/audit_upstream.py をcommit 52bf89b2d1e1e86e04cbf167042dee33db1ba671で修正。AST parse errorがあれば非ゼロ終了、Git LFS pointerを別ファイルへ記録する。LFS本体のハッシュ検査とは区別する。今回の修正後runは未取得。前回の16原本/8301 blob/5338 AST/0 errorsはrun 47106961250の記録として維持。17原本の成功は主張しない。
## MHR/SAM 3D Body
MHR commit 137525d1f27011afe65e475b9b3071518d43f954、README blob 4a31eeaf417931acaf05dbc00b4818556ee2372f 179–189行：形状45（身体20・頭20・手5）、pose204、expression72。LICENSE blob d645695673349e3947e8e5ae42332d0ac3164cd7はApache-2.0。READMEでは別途アセット取得が必要。アセットの同梱条件は個別確認。https://github.com/facebookresearch/MHR
SAM 3D Body commit b5c765a0d89d789985e186d396315e7590887b94、LICENSE blob e58d758cc3d92e6d1a57b52f7e4d203d02a67e98、21–27行に条件付き使用・複製・配布許諾。https://huggingface.co/facebook/sam-3d-body-dinov3 はアクセス承認制。条件付き再配布の記載と、実際の重み・アセット取得/配布許諾を混同しない。
SAM 3D Bodyは単画像推定。写真間で共通の45パラメータを推定する公式経路は未確認。MHRの形状分離は複数写真統合を証明しない。内部3D計算が必要な候補であり、3Dメッシュ構築を採用しないという既存方針を無断変更しない。
## 判定
人物の可視特徴を用いた2D追加学習候補は既出。隠れた形状の正確な復元や複数写真統合は保証しない。体型統合の既存実装、CRM人体6面精度、依存・再配布、全コード意味解析は未完了。工程01継続。アプリ本体・AI演算は今回変更していない。
