# 導入マニュアル — Skill Audit Guard（スキル監査ガード）

## 前提環境
- Python 3.9以上（標準ライブラリのみ。pip install不要、ネットワーク不要、完全ローカル実行）
- 監査対象：フォルダ直下に SKILL.md を置いたスキルフォルダ群

## インストール
1. 本フォルダを `skill-audit-guard` という名前のフォルダにコピーする（フォルダ名 = SKILL.mdのname）
2. エージェントのスキル配置先へ置く（例：`.claude/skills/skill-audit-guard/`）
3. 動作確認（本フォルダ自体を監査対象にして、監査が働くことを確認）：
   ```
   # 本フォルダの親フォルダから実行する例
   python3 skill-audit-guard/scripts/skill_audit.py skill-audit-guard --format md
   ```
   本フォルダ自体は「指摘なし・終了コード0」になるのが正常です（文書中の危険パターンの言及箇所には audit-ignore を付けてあります）。出力の形式例は `sample-free/sample-audit-report.md` を参照

## 使い方
- エージェントに：「このスキルフォルダ群を公開前に監査して」と渡すだけ
- スクリプト単体 / CI組み込み：
  ```
  python3 scripts/skill_audit.py ./skills --format md --out audit-report.md
  python3 scripts/skill_audit.py ./skills --format json   # CI連携用
  ```
- 終了コード：0=ERROR/CRITICALなし、1=ブロッカーあり、2=パス不正。CIでは終了コード1でマージを止める運用を想定

## 指摘コードの見方
- SEC001/SEC002（CRITICAL）：秘密情報パターン、危険なシェル/コードパターン。公開・導入のブロッカー
- FM000-FM010・FM012（ERROR）：frontmatter不適合（FM012は compatibility 500文字超）。読み込み失敗やclaude.aiアップロード拒否の原因
- FM011 / BD001-BD003（WARN）：未知フィールド、descriptionに「いつ使うか」がない、本文が短い等の品質問題
- RF001（ERROR）：本文から参照している相対ファイルが存在しない

## 誤検知と抑制（audit-ignore）
- パターン定義そのものや、危険パターンを「説明として言及」しているだけの行は誤検知しうる
- 対象行に `audit-ignore` と書くとその行をスキャン対象から外す（例：`# audit-ignore: detector definition`、`<!-- audit-ignore: prose mention -->`）
- 抑制は行単位。安易な全面抑制は監査の意味を失うため、理由を併記する運用を推奨

## トラブルシュート
- skills_checked が0 → ルート指定が違う。各スキルフォルダ直下に SKILL.md がある構造か確認
- good なはずのスキルに BD002 → 本文200文字未満の警告。実質のある手順を書くこと（スタブ検出は仕様）

## 制限（正直な明記）
- パターンベースの静的検査であり、クリーンな結果は「安全の証明」ではない。難読化されたコードや実行時ダウンロードは検出できない場合がある
- frontmatter検査はAgent Skillsオープン仕様＋claude.aiアップロード規則に基づく。他エージェント固有の拡張フィールドは FM011（WARN）として表示される
