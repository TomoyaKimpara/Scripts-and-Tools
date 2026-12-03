Camera Time Remap 1.0 — Fusion Studio 21 / Windows

実装
Camera3Dを新規作成し、元カメラのTransform・レンズ等35個の数値入力を指定時刻のExpressionで参照します。回転順・Projection・FilmGate等7項目は作成時にコピーします。元カメラは残します。元カメラの名前は作成後に変更しないでください。

インストール
1. CameraTimeRemap.py と LinkCameraTimeToRetime.py を Fusion の Scripts:Comp フォルダへコピーします。
   一般的なユーザーパス: %APPDATA%\Blackmagic Design\Fusion\Scripts\Comp
   確実な確認方法: Fusion ConsoleをLuaにし、print(comp:MapPath("Scripts:Comp")) を実行。
2. Scriptsメニューに現れない場合はFusionを再起動します。
3. Pythonスクリプトを実行できるよう、Fusion Preferences の Scripting で対応するPython環境を設定してください。本パッケージはPython 3です。

使い方
1. Alembicから読み込んだ CamRig_Camera001（Camera3D）を1個選択。
2. Scripts > CameraTimeRemap を実行。
3. 新しいCameraTimeRemapの3D出力をMerge3Dのカメラ入力へ接続し、元カメラのMerge3Dへの接続を外します。Object側の接続はそのままです。両方のカメラをMerge3Dに接続しないでください。
4. InspectorのTime Remapページで制御します。
   Source Time: 初期Expressionは time。キーフレームを打つ場合はExpressionを削除してAnimate。
   Speed: 時間の倍率。初期値1、0.5で半速。
   Offset: 参照フレームに加算。
   Reverse: Time Pivotを中心に時間を反転。
   Freeze: Freeze Frameを参照。OffsetはFreeze時も加算。
   Time Pivot: 倍率・反転の基準フレーム。
   Effective Source Time: 実際に参照するフレーム。直接編集しないでください。

時間式
FreezeがON: T = Freeze Frame + Offset
それ以外: T = Time Pivot + (Source Time - Time Pivot) × Speed × (Reverse ? -1 : 1) + Offset
Speedのキーフレームは速度の積分ではありません。滑らかな速度変化はSource Timeのカーブで作ってください。
例: 1001〜1100を逆再生する場合、Source Time=time、Time Pivot=1050.5、Reverse=ON。
フレーム番号はFusionコンポジションの絶対フレームです。秒やタイムコードではありません。
範囲外は元カメラのカーブの外挿に従います。自動クランプしません。

同じ階層のRetimeとのリンク
A. 推奨: Source Timeを右クリック > Expression。ピックウィップでRetimeの「参照フレーム番号」の数値コントロールへリンク。
B. CameraTimeRemapを選択し LinkCameraTimeToRetime を実行。Retimeのノード名と入力IDを指定。
   入力IDは表示名と異なる場合があります。Retimeを選択しConsole (Lua)で以下を実行:
   for _,i in pairs(comp.ActiveTool:GetInputList()) do local a=i:GetAttrs(); if a.INPS_DataType=="Number" then print(a.INPS_ID, a.INPS_Name) end end
   例: Retime1:GetValue("SourceTime", time)
   Retimeにフレーム番号が公開されていない場合はリンクできません。Speed値をSource Timeに接続しないでください。
   完全同期する設定: Speed=1、Offset=0、Reverse=OFF、Freeze=OFF。
   Retimeが0始まりでカメラが1001始まりならOffset=1001など、実データに合わせます。
   キーフレームとリンクは同時に持てません。リンクはSource Timeの既存Expressionを置き換えます。
   カメラからRetimeへ逆に依存させる循環参照は避けてください。

対応範囲
・Camera3Dの公開Transform、Pivot、Scale、Target、焦点距離、画角、フィルム幅高さ、レンズシフト、クリップ面、フォーカス等。
・回転順など非数値設定は作成時のみコピー。後から元カメラで変更した場合は再作成。
・Alembicの3Dシーン出力内部にしか存在しないカメラ、親シーンによるワールド変換、接続されたステレオカメラは対象外。先に単独のCamera3Dへベイクが必要です。
・画像平面/マテリアルや任意のカスタムコントロールは複製しません。
・Sourceのアニメーション自体は複製せずライブ参照。元ノードを削除しないでください。
・自動配線の変更は行いません。Undoで作成・リンクを戻せます。

検証結果 2026-12-03
接続できた実機: DaVinci Resolve Studio 21.1.0.17 / WindowsのFusionエンジン。
Fusion Studio 21単体は接続できず、単体実機でのテストは未実施。
テスト用の新規コンポジションで検証。利用者の既存コンポジションは編集していません。
人工カメラのX位置: frame 0→0、frame 100→100。
外部ノードの数値フレーム time*0.5 をSource Timeへリンク。
評価frame 40:
・外部リンクのみ → X=20: PASS
・Speed=2 → X=40: PASS
・Speed=1、Offset=10 → X=30: PASS
・Reverse=ON、Pivot=50、Offset=0 → X=80: PASS
・Freeze=ON、Freeze Frame=17、Offset=3 → X=20: PASS
Source TimeのBezierSplineを0→10、100→90に設定。
100、0、25、75、12.5の順に評価し、カメラX=90、10、30、70、20: PASS (誤差1e-6未満)。
CameraTimeRemapの出力型DataType3D、およびMerge3Dへの接続: PASS。
未検証: 実Alembic、画像のRetimeノード固有入力、レンズ全項目のアニメーション、レンダー画像、モーションブラー、保存再読込、配布リンク用ダイアログのUI操作。
元画像に写るRetimeの製品名・入力IDは取得できていないため、固有IDを決め打ちしていません。

3D直結Fuseの調査結果
公式 Fuse SDK (June 2023) pp.44–47で Input:GetSource(frame) と INP_SendRequest=false を確認。
これは任意時刻で入力を要求するAPIですが、資料にDataType3D/Scene3Dに対するサポート記載は見つかりませんでした。
インストール済みFusion 21同梱 Wireless.fuse は任意データ型への拡張を示唆していますが、標準実装はImageであり、3Dリタイムの成功例ではありません。
実機Camera3Dの出力型はScene3DではなくDataType3Dでした。
したがって「Fuseでは不可能」とは断定しません。一方、3D直結版の動作を保証する根拠も得られていません。未検証のFuseを完成品として配布せず、動作確認できたCamera3D＋Expression方式を実用版としました。
次に3D直結版を検証する場合は、DataType3D入力/出力、GetSource(T)、Merge3D＋Renderer3Dでのカメラ行列・描画比較が必要です。

参照資料
Blackmagic Design Fuse SDK: https://documents.blackmagicdesign.com/UserManuals/Fusion_Fuse_SDK.pdf
Blackmagic Design Fusion scripting guide (GetInput at time、SetExpression等): https://documents.blackmagicdesign.com/UserManuals/Fusion8_Scripting_Guide.pdf
ローカル既存実装: C:\Program Files\Blackmagic Design\Fusion 21\Fuses\Blackmagic\Wireless.fuse
実機API: 接続されたResolve 21.1のFusion scripting API、Camera3D入力/出力属性。
