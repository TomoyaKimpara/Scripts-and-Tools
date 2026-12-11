# Kim_Crop / Kim_Crop_Restore

マスクの共通範囲を切り出し、エフェクト処理の後で元のキャンバス座標へ戻す、Fusion用のCropノード設定です。

## インストール

1. ZIPを展開します。
2. Fusion Studioのコンプを開いて、2つの .setting ファイルをノードエリアへドラッグします。
3. 元画像 → Kim_Crop → 処理ノード → Kim_Crop_Restore の順に接続します。

## 設定と使い方

- **Kim_Crop** のCropタブで、Source Width / Heightに切り出し前の画像サイズを入力します。Bounds Left / Bottom / Right / Topは全フレーム共通の矩形です。座標は元画像の左下が原点で、Right / Topは範囲の外側の座標です。初期値は検証用3840×2160素材で取得した範囲です。
- **Padding (px)** は共通矩形の上下左右に設定したピクセル数を追加します。余白は元画像の端で止まります。
- **Kim_Crop_Restore** の **Auto Size from Source** がオンなら、配布版ではKim_Cropに入力したSource Width / Heightを受け取ります。オフならManual X Size / Y Sizeを使います。出力サイズを変えても、復元位置にはCropの逆オフセットを使います。
- 同じコンプに複数ペアを追加した場合は、RestoreのX/Y SizeおよびX/Y Offsetの式にある `Kim_Crop` を、対応するCropの実際のノード名に変更します。
- 標準の **Auto Crop** ボタンは、この設定の共通範囲を計算するボタンではありません。

## 確認済みの範囲

Resolveの検証コンプで、0〜119フレームのアルファから共通矩形を取得し、処理をバイパスした0・30・119フレームで復元前後のRGBとアルファが一致しました。マスクを接続・編集したら Kim_Crop のCropタブで Update Mask Bounds を押します。コンプのレンダー範囲を走査し、ソース寸法と共通枠を更新します。座標の手入力は不要です。FusionのData Windowを使用するため透明な余白が残る場合があります。編集時の自動実行は行いません。配布ファイルをFusion Studio単体で読み込む動作は未確認です。


