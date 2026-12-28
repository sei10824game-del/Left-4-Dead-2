# 引き継ぎメモ (Left 4 Dead Infected / Forge 1.20.1)

## ビルド
- JDK17必須: `export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64; ./gradlew --no-daemon build` (Windowsは `gradlew.bat build`)
- 出力: `build/libs/l4dinfected-1.0.0.jar`

## バックアップ
- 全面改修前の状態はコミット `2b41f7e`(このブランチの履歴内)。戻す: `git checkout 2b41f7e`

## 構成(サーバー側)
- `L4D.java` 登録(全20種+弾3種+スポーンエッグ+胆汁パーティクル、湧きは `data/.../biome_modifier/spawns.json`)
- `Hostility.java` 非感染モブ全てが感染者を攻撃
- `entity/Infected.java` 基底: action API(`startAction(id,len)`/`onActionTick`、同期済みで攻撃フレームに判定)、`VICTIM`同期(`heldId()`)、死体(`corpseTicks()`)、標的切替(`retarget`)
  - `createNavigation`: 幅0.75超のモブがブロック中央から歩き出せないForgeの問題を回避
  - `lerpTo`: 回転のみのパケットで位置補間が途切れるバニラの問題を回避
- `entity/Grip.java` 拘束/運搬の共通処理(壁の中へ押し込まない、プレイヤーの視点を変えない)

## 構成(クライアント側)
- 旧JSON箱モデルは廃止。`assets/l4dinfected/mesh/NAME.bin`(ボーン・ウェイト付きメッシュ、LOD3段+発光面)と `anim/NAME.bin`(焼き込み済みクリップ)を `Rig` が読む
- `AnimState` 個体ごとの再生(実移動距離で歩行位相、攻撃クリップ、クロスフェード、被弾のけぞり、視線、揺れ骨)→ `InfectedModel` がCPUスキニングで通常の四角形を出力(Embeddium可)
- クリップ名: `idle_n walk_n run_n fall death_n deathrun_n a<actionID>[_n]`、末尾`m`は左右反転版
- `VictimPose` 捕まった相手を寝かせる/傾ける、`Tongue` 舌、`TankRockRenderer`、`AcidRenderer`、`BileParticle`

## 素材の生成 (`tools/sculpt/`、要 numpy scipy scikit-image xatlas fast-simplification trimesh numba pillow)
- `build.py [名前]` 造形→メッシュ+テクスチャ / `bakeanim.py [名前]` モーション→anim / `textures.py` 舌・酸・胆汁
- 造形は `creatures.py`(コモン・亜種) `creatures2.py`(特殊・ボス・岩・酸塊)、モーションは `clips.py` `clips2.py`(歩行は `gait.py`、IKは `anim.py`)
- `sizes.py` 全種の見た目の高さ・幅・目線・接地と当たり判定の一覧。体格を変えたら `ClientSetup`(倍率)と `L4D.java`(判定)、`eyeAt()`、掴み位置をこれで揃える
- `animview.py` でモーションの一覧画像を `tools/preview/`(gitignore)へ出力

## 自動動作確認
- サーバー: `L4D_SELFTEST=1 ./gradlew runServer` 全20種を戦わせ、300体密集テストも実行(`L4DTEST`行)
- クライアント: `tools/shots.sh 台本.txt` Xvfbで実機を動かし `run/shots/` に撮影(台本の書式は `client/ShotTest.java`)。先にサーバーを一度起動して `run/world` を作っておく
- 確認済み: 全種の見た目・待機、各種の主要攻撃、移動、死亡、プレイヤーが捕まる全パターン、Embeddium 0.3.31同時使用、100体の群れ

## 未確認 / 次の候補
- ユーザー環境の残りのMOD(brute_force_rendering_culling、entityculling等)との同時起動、シェーダー
- サウンドは現状バニラ流用。バランス・スポーン重みの調整
- 見た目は全て独自デザイン(原作の外観・ロゴ・素材は使わない)。表示名も汎用名
