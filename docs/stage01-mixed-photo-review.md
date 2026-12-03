# 工程01：混在写真の人物特徴抽出調査

## 前回CI結果
https://github.com/wakazo1985/gazo/actions/runs/47089682481
原本11件、Git blob 7424件、Python AST解析4907件、解析エラー0。import、定義、呼び出し索引の収集成功。演算の意味・実機動作の合格ではない。

## 要件
撮影条件を指定しない。座位・立位・見切れ・遮蔽・表情・服装・カメラ条件が異なる入力を混在処理する。人物固有の特徴と変化要因を分離する。見えない身体情報は推定であって観測値ではない。3Dメッシュの構築・出力は不要。権利・同意のある素材を使用する。衣服の領域分離は観測可能な情報の分類であり、衣服を除去した人物画像の生成は要件ではない。

## 公式コード確認
- PhotoMaker: https://github.com/TencentARC/PhotoMaker/blob/main/photomaker/pipeline.py (blob fde851215f049f159289688800f4b48f48ca8f0f)。617–639行で入力画像をリスト化し枚数を取得、698–708行で画像をID encoderに渡す。https://github.com/TencentARC/PhotoMaker/blob/main/photomaker/model.py (blob 7b56d7cb990fd3b21774e6bec08beadd6fe7445f) 95–107行で画像ごとにCLIP特徴を抽出・結合、48–85行でトークンに融合。複数参照画像の条件付けであって人物別の重み学習ではない。入力枚数はトークン長・メモリ制約を受ける。顔の同一性候補であり全身体型・遮蔽対応を保証しない。V1コード・重みはApache-2.0との公式説明あり、基盤モデル・第三者部品は別確認。V2はInsightFaceの公開重みに非商用研究制限あり。https://github.com/TencentARC/PhotoMaker/blob/main/README_pmv2.md
- SAM 3D Body: https://github.com/facebookresearch/sam-3d-body/blob/main/sam_3d_body/sam_3d_body_estimator.py (blob e22652e56061c3e3ff0d577d1909452db60ca61f) 107–150行でbbox・マスク条件、191–209行で2D/3D特徴点、姿勢、shape_paramsを個別出力。画像ごとの係数を取得する補助候補。複数画像の信頼度付き統合や隠れた形状の実測精度は保証されない。内部メッシュ計算を含むため最終メッシュ作成と区別し、採用要否は未確定。重みアクセス・同梱条件も要確認。
- SCHP: https://github.com/GoGoDuck912/Self-Correction-Human-Parsing/blob/master/simple_extractor.py (blob ae7e4249caf9ca8c730e6f1fd4161c5c0d916aec) 32–45行にLIP/ATR/Pascalの衣服・身体領域分類、116行以降の前処理、143行にargmaxによる分類マスク生成。見えている衣服・身体・髪の分離候補。遮蔽部の実形状を復元する機能ではない。コードMIT、学習済み重みの再配布は別確認。
- HuManiFlow: https://github.com/akashsengupta1997/HuManiFlow/blob/main/README.md (blob b3f8cea106f7063786f0532ccee6629703cda161) 56–79行にSMPL、HRNet、モデル重みの依存、95–96行に2D特徴点再投影と形状・姿勢分布を用いる最適化。単画像分布推定の候補。SMPLと重みの利用・再配布条件、Windows/Blackwell、最終3D構築なしという方針との適合を確認するまで採用保留。
- MediaPipe Pose Landmarker: https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker — 33点とvisibility/presence。可視性の判定に使える候補であり、体型寸法や観測真値を保証しない。
- MediaPipe Face Landmarker: https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker — 52表情係数、顔特徴点。表情を別データとして記録する候補。人物別の顔形状学習ではない。
- DECA: https://github.com/yfeng95/DECA — 顔形状、表情、照明を推定するが非商用科学研究条件。採用保留。
- MagicPose: https://proceedings.mlr.press/v235/chang24d.html — 外見と動作の分離を学習。画像ごとの人物固有学習と区別。既報のライセンス制約を保持。

## 複数写真統合の裏付け
https://arxiv.org/abs/2103.10978 — 写真ごとの身体形状分布を確率的に統合する研究。複数写真で形状推定指標の改善を報告。該当論文そのものの公式実装は今回確認できず、独自演算を導入しない。
HuManiFlowをこの論文の複数写真統合実装と混同しない。

## 追加調査
a2d895d1f653090ce4ab274b99955141bd5babb3 にPhotoMaker、SCHP、HuManiFlowを追加し、原本ハッシュ・Python AST索引の検査対象とした。完了判定は実行結果取得後。

## 検証ケース
権利・同意のある成人写真で以下をテストする：立位と座位の混在、顔アップと全身の混在、脚の見切れ、腕の遮蔽、表情の差、異なる服装、角度の差、顔だけ/身体だけ、写真1枚、追加写真による更新。検出不能な部位を正常値として学習しない。元画像と生成補完を区別。別に保留した写真で顔・体型・姿勢の分離と再現性を評価する。
閾値・採用モデル・VRAM実測は未確定。指定6面図の生成器も未確定。工程01の全コード意味解析・依存関係・重みの同梱条件は未完了。工程02へ進めない。
