# -*- coding: utf-8 -*-
"""アプリ5本の製品ページの中身（アプリのコードで確認した事実だけ。価格・公開前の機能は書かない）。
2026-12-01 に store-tools/gen_site_pages.py から移した。以後はここが正。
colors = (濃い色, 明るい色, アクセント, うすい地色, 線の色)。shots = 画面画像の枚数（img/app/<slug>-N.webp）。
"""

APPS = [
    dict(
        slug="nyanjin", repo="neko-care", ios="6803513033", pkg="co.steelstyle.nekocare", en="kidney-notes",
        name="にゃん腎ノート", category="猫の腎臓病",
        title="にゃん腎ノート｜猫の腎臓病の記録アプリ（皮下点滴・お薬・体重・腎数値）",
        desc="猫の慢性腎臓病（CKD）のケアを記録するアプリ。皮下点滴・お薬・体重を毎日ワンタップで記録し、腎数値のグラフと獣医さんに見せるPDFにまとめられます。記録は無料・広告なし。",
        lead="腎臓病の猫さんと暮らす方の、毎日の記録帳です。",
        who="慢性腎臓病（CKD）と診断された猫さんと暮らしていて、皮下点滴やお薬、体重を毎日つけている方に向けたアプリです。",
        colors=("#4A3B12", "#F7CE5E", "#F5BE3D", "#FBF6EA", "#F0EBDD"),
        feats=[
            ("毎日の記録をワンタップで", "皮下点滴（量のボタンと注射部位のローテーション）、お薬（リマインダーと残りの数のお知らせ）、体重、食欲、飲水、嘔吐などを、1日30秒ほどで記録できます。"),
            ("腎数値をグラフで", "動物病院で受けた検査のCREA・BUN・SDMA・リン・カルシウムを記録して、経過をグラフで見られます。検査票の写真もいっしょに残せます。"),
            ("獣医さんに見せるレポート", "毎日の記録と検査値を、30日・90日分のPDFにまとめます。嘔吐や食欲が落ちた日は色で分かります。受診のときに見せたり、印刷したりできます。"),
            ("足あとスタンプ", "記録した日に、小さな足あとがつきます。記録できなかった日を責めることはありません。"),
        ],
        free="毎日の記録機能はすべて無料・回数の制限なしで使えます。リマインダーも無料です。",
        premium=["2匹目以降の猫の登録", "15日以上前のグラフ表示", "先生に見せるPDFの書き出し（初回は無料）"],
        faq=[
            ("無料でどこまで使えますか？", "毎日の記録（皮下点滴・お薬・体重など）は、すべて無料・回数の制限なしで使えます。プレミアムは、2匹目以降の登録、15日以上前のグラフ、PDFの書き出しのための任意の定期購入です。"),
            ("記録したデータはどこに保存されますか？", "お使いのスマートフォンの中に保存されます。アカウント登録は不要です。機種変更に備えて、アプリからバックアップを書き出せます。"),
            ("診断や治療のアドバイスはしてくれますか？", "いいえ。にゃん腎ノートは記録のための道具で、診断や治療の判断はしません。体調やお薬のことは、かかりつけの獣医さんにご相談ください。"),
            ("iPhoneとAndroidのどちらで使えますか？", "App Store（iPhone）とGoogle Play（Android）の両方で配信しています。"),
            ("複数の猫を記録できますか？", "1匹目は無料で記録できます。2匹目以降の登録はプレミアムの機能です。"),
        ],
    ),
    dict(
        slug="wanshin", repo="wanshin", ios="6804596489", pkg="co.steelstyle.wanshin", en="heart-notes",
        name="わん心ノート", category="犬の心臓病",
        title="わん心ノート｜犬の心臓病の記録アプリ（寝ているときの呼吸数・お薬・咳）",
        desc="犬の心臓病（僧帽弁閉鎖不全症など）のケアを記録するアプリ。寝ているときの呼吸数をタップで数えて記録し、お薬・咳・体重とあわせて獣医さんに見せるPDFにまとめられます。記録は無料・広告なし。",
        lead="心臓病のわんちゃんと暮らす方の、毎日の記録帳です。",
        who="僧帽弁閉鎖不全症などの心臓病と言われたわんちゃんと暮らしていて、寝ているときの呼吸数やお薬を毎日記録している方に向けたアプリです。",
        colors=("#5C1F18", "#F09A8C", "#E37465", "#FDF3F1", "#F2E2DF"),
        feats=[
            ("暗いところでも呼吸数を数えられる", "呼吸1回ごとに画面をタップすると、30秒で1分あたりの回数を出して記録します。暗い画面の夜用モードがあり、寝ているわんちゃんを起こさずに数えられます。"),
            ("心臓のケアをひとまとめに", "お薬（リマインダーと残りの数のお知らせ）、咳の回数、ふらつき、おしっこ、食欲、飲水、体重、メモを、毎日の記録にまとめられます。"),
            ("お薬の量の変更を記録", "獣医さんからの量の変更を、日付とメモつきで残せます。今の量がいつでも分かり、呼吸数のグラフにも変更した日が出ます。"),
            ("心臓の検査とステージ", "LA/Ao、FS、心拍数、VHS、LVIDDN、NT-proBNP の検査値と、獣医さんから伝えられたステージ、検査票の写真を残せます。"),
            ("獣医さんに見せるレポート", "呼吸数の推移、お薬の変更日、毎日の記録、検査値を、30日・90日分のPDFにまとめます。"),
        ],
        free="毎日の記録機能・呼吸数カウンター・リマインダー・直近14日のグラフは無料で使えます。",
        premium=["2頭目以降のわんちゃんの登録", "15日以上前のグラフ表示", "獣医師に見せるPDFの書き出し（初回は無料）"],
        faq=[
            ("寝ているときの呼吸数はどう数えますか？", "ぐっすり寝ているときに、胸やお腹が上がって下がるのを1回として、呼吸ごとに画面をタップします。30秒たつと、アプリが1分あたりの回数を出して記録します。どのくらいが目安かは、かかりつけの獣医さんにご確認ください。"),
            ("無料でどこまで使えますか？", "毎日の記録、呼吸数カウンター、リマインダー、直近14日のグラフは無料です。プレミアムは、2頭目以降の登録、長い期間のグラフ、PDFの書き出しのための任意の定期購入です。"),
            ("データはどこに保存されますか？", "お使いのスマートフォンの中に保存されます。アカウント登録は不要です。"),
            ("診断や治療のアドバイスはしてくれますか？", "いいえ。わん心ノートは記録のための道具で、診断や治療の判断はしません。体調やお薬のことは、かかりつけの獣医さんにご相談ください。"),
            ("ブラウザで呼吸数を数えることはできますか？", "はい。アプリを入れる前に試せる呼吸数カウンターを用意しています（下のリンクから使えます）。"),
        ],
        tool=("/tools/kokyu-counter/", "ブラウザで使える呼吸数カウンター"),
    ),
    dict(
        slug="nyanto", repo="nyanto", ios="6804601362", pkg="co.steelstyle.nyanto", en="diabetes-notes",
        name="にゃん糖ノート", category="猫の糖尿病",
        title="にゃん糖ノート｜猫の糖尿病の記録アプリ（インスリン・血糖値・体重）",
        desc="猫の糖尿病のケアを記録するアプリ。朝夕のインスリンと血糖値をワンタップで記録し、1日の血糖曲線や体重の推移、獣医さんに見せるPDFにまとめられます。記録は無料・広告なし。",
        lead="糖尿病の猫さんと暮らす方の、毎日の記録帳です。",
        who="糖尿病と診断された猫さんと暮らしていて、インスリンや血糖値、体重を毎日記録している方に向けたアプリです。",
        colors=("#0E4A42", "#6FCCBE", "#45A899", "#F0F8F6", "#E4EEEC"),
        feats=[
            ("インスリンと血糖値をワンタップで", "朝と夜の注射を単位のボタンで、血糖値は1日に何回でも記録できます。体重、食欲、飲水、おしっこ、嘔吐、メモも。注射・お薬・通院のリマインダーもあります。"),
            ("目標の範囲つきの血糖曲線", "1日の血糖値を24時間のグラフで、最小・平均・最大とあわせて見られます。獣医さんと決めた目標の範囲を入れると、帯で表示されます。アプリが範囲をすすめることはありません。"),
            ("推移と検査値", "1日の血糖値の幅と平均の推移、体重の推移、動物病院でのフルクトサミン・血糖値・ALTを、検査票の写真とあわせて残せます。"),
            ("獣医さんに見せるレポート", "体重、朝夕のインスリンの単位、血糖値、食欲、嘔吐を日ごとに並べた30日・90日分のPDFを作れます。"),
        ],
        free="毎日の記録機能・リマインダー・直近14日のグラフは無料で使えます。血糖値は mg/dL と mmol/L を切り替えられます。",
        premium=["2匹目以降の猫の登録", "15日以上前のグラフ表示", "獣医師向けPDFの書き出し（初回は無料）"],
        faq=[
            ("インスリンの量をアプリがすすめることはありますか？", "ありません。にゃん糖ノートは記録のための道具で、インスリンの量や血糖値の目標をすすめることはしません。獣医さんの指示に従ってください。"),
            ("無料でどこまで使えますか？", "毎日の記録、リマインダー、直近14日のグラフは無料です。プレミアムは、2匹目以降の登録、長い期間のグラフ、PDFの書き出しのための任意の定期購入です。"),
            ("血糖値の単位は選べますか？", "mg/dL と mmol/L を切り替えられます。"),
            ("データはどこに保存されますか？", "お使いのスマートフォンの中に保存されます。アカウント登録は不要です。"),
            ("iPhoneとAndroidのどちらで使えますか？", "App Store（iPhone）とGoogle Play（Android）の両方で配信しています。"),
        ],
    ),
    dict(
        slug="nyanko", repo="nyanko", ios="6808562981", pkg="co.steelstyle.nyanko", en=None,
        name="にゃん甲ノート", category="猫の甲状腺機能亢進症",
        title="にゃん甲ノート｜猫の甲状腺機能亢進症の記録アプリ（お薬・体重・T4）",
        desc="猫の甲状腺機能亢進症のケアを記録するアプリ。甲状腺のお薬と体重を毎日記録し、T4と腎臓の検査値を並べて経過を見られます。獣医さんに見せるPDFも作れます。記録は無料・広告なし。",
        lead="甲状腺の病気の猫さんと暮らす方の、毎日の記録帳です。",
        who="甲状腺機能亢進症と診断された猫さんと暮らしていて、お薬や体重、検査の数値を記録している方に向けたアプリです。",
        colors=("#3E3560", "#B4A8DA", "#9B8CC4", "#F5F2FB", "#E9E4F4"),
        feats=[
            ("甲状腺のお薬と体重を毎日", "甲状腺のお薬を、時刻と錠数（1/4錠きざみ）で記録できます。体重、食欲、飲水、おしっこ、嘔吐、ほかのお薬のチェックもいっしょに。"),
            ("甲状腺と腎臓を並べて見る", "T4 と、クレアチニン・BUN・SDMA・リン・ALT を記録して、同じ期間で並べて経過を見られます。検査票の写真も残せます。"),
            ("体重の変化をグラフで", "毎日の体重をグラフで見守れます。"),
            ("獣医さんに見せるレポート", "毎日の記録と検査値をPDFにまとめて、受診のときに見せたり共有したりできます。"),
        ],
        free="毎日の記録機能・リマインダー・直近14日のグラフは無料で使えます。",
        premium=["2匹目以降の猫の登録", "15日以上前のグラフ表示", "獣医師向けPDFの書き出し（初回は無料）"],
        faq=[
            ("無料でどこまで使えますか？", "毎日の記録、リマインダー、直近14日のグラフは無料です。プレミアムは、2匹目以降の登録、長い期間のグラフ、PDFの書き出しのための任意の定期購入です。"),
            ("お薬の量の判断はしてくれますか？", "いいえ。にゃん甲ノートは記録のための道具で、診断やお薬の量の判断はしません。かかりつけの獣医さんにご相談ください。"),
            ("腎臓の数値もいっしょに記録できますか？", "はい。T4 と並べて、クレアチニン・BUN・SDMA・リン・ALT を記録できます。"),
            ("データはどこに保存されますか？", "お使いのスマートフォンの中に保存されます。アカウント登録は不要です。"),
            ("iPhoneとAndroidのどちらで使えますか？", "App Store（iPhone）とGoogle Play（Android）の両方で配信しています。"),
        ],
    ),
    dict(
        slug="arekko", repo="arekko", ios="6815609612", pkg="co.steelstyle.arekko", en=None,
        name="アレルギーっ子ノート", category="子どもの食物アレルギー",
        title="アレルギーっ子ノート｜子どもの食物アレルギーの記録アプリ（食物日誌・負荷試験・症状）",
        desc="子どもの食物アレルギーの記録アプリ。食べたもの・症状・負荷試験や医師の指示による自宅での摂取を1冊にまとめ、受診用の食物日誌PDFや預け先向けの共有カードを作れます。記録は無料・広告なし。",
        lead="食物アレルギーのお子さんと暮らす方の、記録帳です。",
        who="食物アレルギーのあるお子さんの、毎日の食事や症状、負荷試験の経過を記録しておきたい保護者の方に向けたアプリです。",
        colors=("#2F5A3A", "#9FCDAA", "#7CB08A", "#F2F8F3", "#E2EFE5"),
        feats=[
            ("食べたものと症状を記録", "食事の記録に、写真（最大3枚）とメモを残せます。症状は部位ごとのチェックで、あったこと・なかったことを観察したまま記録できます。"),
            ("負荷試験と自宅での摂取", "病院での負荷試験や、医師の指示による自宅での摂取を、量と症状の有無とあわせて記録できます。「症状なし」もきちんと残せます。"),
            ("アレルゲンごとの状態", "医師から伝えられた状態（除去・一部解除・解除など）を、アレルゲンごとに転記しておけます。アプリが状態の変更をすすめることはありません。"),
            ("受診用のPDFと共有カード", "受診のときに見せる食物日誌PDFや、保育園・祖父母の家など預け先に渡す共有カードを作れます。"),
        ],
        free="毎日の記録機能は無料で使えます。履歴とカレンダーは直近90日、食物日誌PDFは直近14日分まで無料です。",
        premium=["全期間の履歴・カレンダー（無料は直近90日）", "食物日誌PDFの期間無制限", "負荷試験サマリーPDF", "預け先向け「共有カード」PDF"],
        faq=[
            ("食べてよいものを教えてくれますか？", "いいえ。アレルギーっ子ノートは記録のための道具で、判定や助言はしません。食べてよいもの・量・試し方は、必ず主治医の指示に従ってください。"),
            ("無料でどこまで使えますか？", "毎日の記録は無料です。履歴とカレンダーは直近90日、食物日誌PDFは直近14日分まで無料です。プレミアムは、全期間の履歴や負荷試験サマリーPDF、共有カードのための任意の定期購入です。"),
            ("保育園や祖父母に情報を渡せますか？", "預け先向けの共有カードをPDFで作れます（プレミアム）。"),
            ("データはどこに保存されますか？", "お使いのスマートフォンの中に保存されます。アカウント登録は不要です。"),
            ("iPhoneとAndroidのどちらで使えますか？", "App Store（iPhone）とGoogle Play（Android）の両方で配信しています。"),
        ],
    ),
]


# ---------- 英語のアプリページ（2026-12-01 に手書きのHTMLから移した。以後はここが正） ----------
EN_APPS = [{'slug': 'kidney-notes',
  'ja': 'nyanjin',
  'ios': '6803513033',
  'pkg': 'co.steelstyle.nekocare',
  'color': 'jinzo',
  'name': 'Kidney Notes for Cats',
  'title': 'Kidney Notes for Cats — CKD care log: fluids, meds & labs',
  'desc': 'A gentle daily care log for cats with chronic kidney disease. One-tap logging for sub-Q fluids, meds and weight, kidney value charts, and a '
          'vet-ready PDF. Logging is free, no ads.',
  'tag': 'A gentle daily care log for cats with chronic kidney disease (CKD)',
  'feats': [('One-tap daily logging',
             'Sub-Q fluids (with amount presets and injection-site rotation), medications with reminders and stock alerts, weight, appetite, water, vomiting '
             'and more — designed to take under 30 seconds a day.'),
            ('Kidney values, charted', 'Log CREA, BUN, SDMA, P and Ca from vet visits and see the trend over time. Keep photos of the lab reports too.'),
            ('A report your vet can read in seconds',
             'Your daily log and lab values become a clean 30/90-day PDF — days with vomiting or low appetite are highlighted. Show it at the clinic or print '
             'it.'),
            ('Paw Prints',
             'A small paw stamp for every day you log. Milestones are celebrated gently — and skipped days are never scolded. Care is hard enough.')],
  'free_html': '<strong>Free, forever:</strong> all daily logging features, unlimited entries, reminders. <strong>Premium</strong> ($4.99/month or '
               '$34.99/year, 7-day free trial on yearly) unlocks multiple cats, full history charts and the vet-ready PDF export. Your data stays on your '
               'device.',
  'disc': None,
  'made': 'made in Japan, built with the help of cat owners.',
  'support': 'mailto:koichiro_hayashi@steelstyle.co.jp'},
 {'slug': 'heart-notes',
  'ja': 'wanshin',
  'ios': '6804596489',
  'pkg': 'co.steelstyle.wanshin',
  'color': 'shinzo',
  'name': 'Heart Notes for Dogs',
  'title': 'Heart Notes for Dogs — MMVD care log: breathing rate, meds & heart tests',
  'desc': 'A care log for dogs with heart disease (MMVD). Count sleeping breathing rate with night mode, log cough, meds and dose changes, keep heart test '
          'results, and share a vet-ready PDF. Logging is free, no ads.',
  'tag': 'The whole heart log in one place, for dogs with heart disease (MMVD)',
  'feats': [('Count breaths, even in the dark',
             'Tap once for each breath; after 30 seconds the app works out breaths per minute and saves it. Night mode gives you a dark, dim screen so you can '
             "count your dog's sleeping breathing rate (SRR) without turning on the lights."),
            ('The whole heart log in one place',
             'Meds with reminders and low-stock alerts, cough count, fainting or wobbliness, urination, appetite, water, weight (kg or lb) and notes — all in '
             'one daily log.'),
            ('Every dose change, kept on record',
             'Log each new dose from your vet with the date and a note. The current dose is always visible, and dose-change days are marked on the breathing '
             'chart.'),
            ('Heart tests and stage',
             'Keep LA/Ao, FS, heart rate, VHS, LVIDDN and NT-proBNP from each visit, the ACVIM stage your vet gave you, and photos of the reports.'),
            ('A report your vet can read in seconds',
             'A 30- or 90-day PDF with the breathing-rate trend, dose-change markers, a day-by-day log and your heart test results. Show it at the clinic, '
             'share it or print it.')],
  'free_html': '<strong>Free, forever:</strong> every logging feature, reminders, and charts for the last 14 days. <strong>Premium</strong> (optional '
               'subscription, 7-day free trial on the yearly plan) adds 30- and 90-day charts, the vet-ready PDF export (your first PDF is free) and more than '
               'one dog. Your data stays on your device.',
  'disc': "Heart Notes is a record-keeping tool. It does not diagnose, treat or give veterinary advice. Please talk to your veterinarian about your dog's "
          'health and medication.',
  'made': 'made in Japan, built with the help of dog owners.',
  'support': './support.html'},
 {'slug': 'diabetes-notes',
  'ja': 'nyanto',
  'ios': '6804601362',
  'pkg': 'co.steelstyle.nyanto',
  'color': 'tonyo',
  'name': 'Diabetes Notes for Cats',
  'title': 'Diabetes Notes for Cats — insulin & BG curve log for diabetic cats',
  'desc': 'A daily care log for cats with diabetes. One-tap insulin shots and BG readings, BG curves with the target band you set with your vet, fructosamine, '
          'weight in kg or lb, and a vet-ready PDF. Logging is free, no ads.',
  'tag': 'A daily insulin & BG log for cats with diabetes',
  'feats': [('One-tap insulin & BG logging',
             'Log AM and PM shots with dose buttons in units, and as many BG readings a day as you take. Weight (kg or lb), appetite, water, urination, '
             'vomiting and notes too — plus reminders for shots, meds and vet visits.'),
            ('BG curves with your target band',
             "See each day's BG curve on a 24-hour chart with min, average and max. Enter the target range you agreed with your vet and it appears as a shaded "
             'band — the app never suggests a range of its own.'),
            ('Trends and lab results',
             'Daily BG range and average over time, weight trends, and fructosamine, clinic BG and ALT from vet visits — with photos of the lab reports.'),
            ('A report your vet can read in seconds',
             'A 30- or 90-day PDF: a day-by-day table of weight, AM/PM insulin units, BG readings, appetite and vomiting, plus your lab results. Show it at '
             'the clinic, share it or print it.')],
  'free_html': '<strong>Free, forever:</strong> every logging feature, reminders, and charts for the last 14 days. <strong>Premium</strong> (optional '
               'subscription, 7-day free trial on the yearly plan) adds 30- and 90-day charts, the vet-ready PDF export (your first PDF is free) and more than '
               'one cat. Your data stays on your device. Log BG in mg/dL or mmol/L.',
  'disc': 'Diabetes Notes is a record-keeping tool. It does not diagnose, treat or give veterinary advice, and never suggests insulin doses or BG targets. '
          "Please follow your veterinarian's instructions.",
  'made': 'made in Japan, built with the help of cat owners.',
  'support': './support.html'}]
