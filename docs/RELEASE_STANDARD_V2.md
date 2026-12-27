# BeatSort - Real Labs Release Standard v2 (95 controls)

This is a release evidence register, not a certification. Each future release must satisfy every applicable P0 gate regardless of score. Do not mark PASS without exact commit/tag/artifact, environment, command and result; record N/A with rationale. No release, tag, license or policy changes are authorized by this file.

**Public release scope:** v0.5.0-rc.5+source.1 source-only prerelease

**Historical audit baseline:** 273fc7d916ffe342ed54ddc157d866df51096904 (2026-12-27). The original audit dispositions below are retained for traceability, not automatically carried to later commits.

**Verified documentation and CI main snapshot:** [78d966c73a25a19f5fa0af3ac8ef53e785578f95](https://github.com/reallabsprojects/beatsort/commit/78d966c73a25a19f5fa0af3ac8ef53e785578f95). Contribution guide, PR template, bug report and feature request templates added; existing SHA-pinned CI left unchanged. 20 core source tests and 6 Node transport tests passed locally on this exact commit. Public GitHub Source QA run 52123274559 succeeded on Ubuntu 24.04 and Windows 2022. [Source QA](https://github.com/reallabsprojects/beatsort/actions/runs/52123274559).

**Product-specific blocking gates:** No public installer or executable implied. Validate native GUI, media tools, representative authorized audio BPM/genre accuracy and metadata uncertainty; test copy/undo, original hashes and failure recovery in temporary folders. Verify Qt/FFmpeg rights and corresponding sources before binary distribution, signing, clean install/upgrade/uninstall. Source CI does not prove these binary gates.

Baseline status definitions: PASS = evidence at that historical snapshot; PARTIAL = incomplete proof; FAIL = known unmet control; UNVERIFIED = no sufficient evidence; N/A = not applicable to then-published scope. All next-release controls require fresh evidence; even historical PASS is not approval.

## Register - exact 95 control IDs

| ID | Priority | Criterion | Required evidence | Baseline status | Next-release evidence |
|---|---|---|---|---|---|
| G01.01 | P1 | H1 نام دقیق، یک جمله مسئله + راه‌حل، مخاطب و محدودهٔ پروژه | README در commit نهایی؛ خواندن در موبایل | PASS | Pending exact release evidence |
| G01.02 | P1 | لوگو/بنر هویت مجاز و یکدست؛ Social Preview 1280×640 در صورت امکان، متن خوانا و alt | فایل واقعی، حقوق و نمایش صفحه | PARTIAL | Pending exact release evidence |
| G01.03 | P1 | badge نسخه، CI، لایسنس و زبان فقط اگر دادهٔ معتبر دارد؛ هر badge به صفحهٔ مربوط لینک | GET و تطبیق تگ/نام workflow و نتیجه Run | PARTIAL | Pending exact release evidence |
| G01.04 | P1 | لینک‌های Quick start / Docs / Demo / Releases؛ مسیر داخلی معتبر | بررسی URL و لینک محلی، بدون لینک آزمایشی ظاهراً عمومی | PARTIAL | Pending exact release evidence |
| G01.05 | P1 | Why: ۲–۳ جملهٔ ارزش، جایگزین‌ها با مقایسه منصفانه و بدون ادعای برتری اثبات‌نشده | روش و منبع مقایسه در صورت نیاز | UNVERIFIED | Pending exact release evidence |
| G01.06 | P1 | اسکرین‌شات/GIF واقعی نسخهٔ معرفی‌شده؛ متن/اطلاعات حساس محو؛ نسبت مناسب؛ GIF ترجیحاً زیر ۵MB | فایل، نسخه، شواهد ضبط واقعی، alt/caption | PARTIAL | Pending exact release evidence |
| G01.07 | P0 | ویژگی‌ها دقیقاً با بیلد و آزمون منطبق؛ mockup، کامپایل، تست واحد، شبیه‌سازی، تست native و کاربر واقعی جدا | جدول ادعا ↔ آزمون/نسخه؛ محدودیت‌ها | PARTIAL | Pending exact release evidence |
| G01.08 | P0 | شروع سریع روی محیط تمیز قابل‌تکرار، ابزار/OS/نسخهٔ پشتیبانی‌شده، بدون رمز واقعی | transcript نصب و اجرای کاربر؛ exit code | PARTIAL | Pending exact release evidence |
| G01.09 | P1 | حداقل یک مثال ورودی/خروجی قابل اجرا؛ خطا یا خروجی مورد انتظار؛ پیکربندی نمونه | fixture مصنوعی و دستور اجرا | PARTIAL | Pending exact release evidence |
| G01.10 | P1 | Tech stack و نسخهٔ واقعی، معماری مختصر، Roadmap با انجام‌شده/باز و لینک Issue | README/lockfile/roadmap | PARTIAL | Pending exact release evidence |
| G01.11 | P1 | مستندات FA/EN در صورت مخاطب دوزبانه؛ RTL و LTR درست؛ محدودیت و وضعیت آزمایشی واضح؛ پاراگراف کوتاه و details مناسب | رندر هر دو زبان و بررسی خوانایی | PARTIAL | Pending exact release evidence |
| G01.12 | P1 | لینک LICENSE/CONTRIBUTING/SECURITY/CHANGELOG و راه تماس مجاز؛ نسبت محصول با Real Labs و نام سازنده | لینک‌ها و scope مجوزها | PARTIAL | Pending exact release evidence |
| G02.01 | P1 | About توضیح کوتاه و مشخص؛ هدف حداکثر حدود ۳۵۰ کاراکتر و مطابق محدودیت UI | صفحه About واقعی | PASS | Pending exact release evidence |
| G02.02 | P1 | Website لینک واقعی HTTPS، Topics ۵–۱۰ مرتبط (بدون keyword spam) | تنظیمات/صفحه repo | PASS | Pending exact release evidence |
| G02.03 | P1 | Default branch و visibility مطابق تصمیم مالک؛ repo archive/active درست معرفی شود | حالت فعلی GitHub | PASS | Pending exact release evidence |
| G02.04 | P1 | Social Preview استاندارد، تاریخ و نسخه محصول مشخص؛ نه رندر جعلی | فایل + صفحه واقعی | UNVERIFIED | Pending exact release evidence |
| G02.05 | P1 | Issues فعال در صورت امکان، Discussions/Wiki/Projects/Packages فقط اگر نیاز واقعی و توان نگهداری وجود دارد | وضعیت و دلیل N/A | PARTIAL | Pending exact release evidence |
| G02.06 | P1 | Review/branch protection یا قواعد حفاظت متناسب با تیم و پلن؛ بدون فعال‌سازی خودسرانه | read-only تنظیمات و تصمیم مالک | UNVERIFIED | Pending exact release evidence |
| G02.07 | P0 | License metadata و README با تصمیم حقوقی سازگار؛ مخزن نمایش عمومی لزوماً مجوز اجرا/توزیع ندارد | فایل مجوز و noticeهای منبع | PARTIAL | Pending exact release evidence |
| G02.08 | P2 | Pinهای منتخب، لینک سایت/Linktree و پروفایل برند مطابق نسخهٔ واقعی | پروفایل واقعی بعد از تأیید | UNVERIFIED | Pending exact release evidence |
| G03.01 | P1 | ساختار بر اساس معماری واقعی: src/tests/docs/examples/scripts یا معادل زبان؛ پوشه‌بندی ساده، build خروجی جدا | tree و توضیح | PASS | Pending exact release evidence |
| G03.02 | P1 | `.gitignore` متناسب با stack؛ cache/log/dist/build و secrets؛ فایل release فقط در Releases و نه Git مگر دلیل مشخص | git ls-files و بررسی تغییرات | PARTIAL | Pending exact release evidence |
| G03.03 | P1 | `.editorconfig` در صورت نیاز؛ Encoding UTF-8 و newline/indent مطابق زبان؛ `.env.example` فقط placeholder | فایل‌ها و تست خواندن | PARTIAL | Pending exact release evidence |
| G03.04 | P0 | هیچ کلید، توکن، دادهٔ مشتری/مالی/پزشکی یا private artwork مجازنشده در سورس/تاریخچه/ZIP/لاگ/تصویر | secret scan و بازبینی باینری assets، فقط گزارش redacted | UNVERIFIED | Pending exact release evidence |
| G03.05 | P0 | `LICENSE` قانونی و دقیق برای دامنهٔ کد/مستندات/باینری؛ CC0 یا MIT و غیره فقط با تصمیم مالک؛ `NOTICE`/THIRD_PARTY_NOTICES و provenance دارایی‌ها جدا | license inventory و ریز اجزا، هر مورد unknown = توقف بخش مرتبط | PARTIAL | Pending exact release evidence |
| G03.06 | P1 | CHANGELOG مطابق Keep a Changelog: Added/Changed/Deprecated/Removed/Fixed/Security و نسخه/تاریخ واقعی | تغییرات commit و Release | FAIL | Pending exact release evidence |
| G03.07 | P1 | CONTRIBUTING، CODE_OF_CONDUCT، SECURITY با اطلاعات واقعی تماس و مسئولیت‌ها؛ زمان پاسخ فقط تعهد واقعی | فایل‌ها و لینک گزارش محرمانه | PARTIAL | Pending exact release evidence |
| G03.08 | P1 | manifest stack (`package.json`/`pyproject.toml`/`go.mod`/...) و lockfile برای toolchain قابل‌تکرار | build from clean source | UNVERIFIED | Pending exact release evidence |
| G03.09 | P0 | assets فونت/لوگو/آرت‌ورک/SDK/Qt/FFmpeg/Inno/third-party جدا؛ فایل فونت غیرمجاز redistribute نشود. نام تجاری یا گواهی رسمی ادعا نشود | فهرست مجوزها و منبع، تصمیم ثبت‌شده | UNVERIFIED | Pending exact release evidence |
| G03.10 | P1 | سورس قابل بازتولید با commit/tag؛ نسخه، hash و ساختار ZIP تثبیت‌شده و repo private/public boundaries روشن | checkout و ZIP integrity | PARTIAL | Pending exact release evidence |
| G04.01 | P1 | چهار سطح README/کاربر/توسعه‌دهنده/API متناسب با محصول | فهرست docs و لینک‌ها | PARTIAL | Pending exact release evidence |
| G04.02 | P1 | راهنمای نصب هر محیط ادعاشده، uninstall، upgrade/migration و backup/restore در صورت داده‌دار بودن | اجرای واقعی روی fixture | PARTIAL | Current main documentation: linked SUPPORT.md gives setup and safe recovery guidance; actual clean target install/rollback still pending. |
| G04.03 | P1 | API/CLI/config contract، schema، نمونه ورودی/خروجی، کد خطا و محدودیت | تست قرارداد و help واقعی | PARTIAL | Pending exact release evidence |
| G04.04 | P1 | متغیر محیطی نام، نوع، default/required و اثر امنیتی؛ نه مقدار واقعی | `.env.example` و مستندات | UNVERIFIED | Pending exact release evidence |
| G04.05 | P1 | Troubleshooting/FAQ با پیام خطای دقیق، راه‌حل آزمایش‌شده و rollback امن | issue/QA واقعی | UNVERIFIED | Pending exact release evidence |
| G04.06 | P1 | Architecture و threat model برای پروژه حساس، boundary و non-goals | نمودار و کد واقعی | PARTIAL | Pending exact release evidence |
| G04.07 | P1 | مثال‌های reproducible روی fixture مصنوعی و ورودی مجاز؛ code fence با نوع زبان | اجرای script/command | PARTIAL | Pending exact release evidence |
| G04.08 | P2 | docs site سبک مثل MkDocs/VitePress/Docusaurus/Sphinx فقط در صورت نیاز؛ OpenAPI برای API مناسب | سایت/بیلد و لینک‌های باز | PASS | Pending exact release evidence |
| G04.09 | P1 | بررسی لینک‌های داخلی/خارجی، FAQ نسخه و ترجمه هم‌خوان؛ 404 یا cache قدیمی مشخص شود | گزارش link check | PARTIAL | New local documentation links resolve in staged candidate; exhaustive public links pending. |
| G05.01 | P1 | کد خوانا، توابع کوچک، نام‌گذاری/formatter مطابق زبان، dead code بررسی، تغییر کوچک قابل review | diff و lint | PARTIAL | Pending exact release evidence |
| G05.02 | P0 | از سورس exact commit در checkout تمیز build، dependency install با lock، artifact واقعی | commit SHA، tool versions، build log | PARTIAL | Pending exact release evidence |
| G05.03 | P0 | تست Unit + Integration مسیر اصلی، edge/failure/cancellation و regression با دادهٔ مصنوعی؛ شکست مهم = توقف | نام تست‌ها، exit code، passed/failed/skipped | PASS | Pending exact release evidence |
| G05.04 | P1 | E2E از entrypoint واقعی (CLI/UI/API/host)؛ fake/simulated/real جدا | transcript واقعی، تصاویر و محیط | PARTIAL | Pending exact release evidence |
| G05.05 | P1 | coverage هدف اولیه پیشنهادی ۶۰٪ برای پروژه معمولی در صورت کاربرد، اما کیفیت و مسیرهای حساس مهم‌تر؛ عدد به زور بالا نرود | coverage report و آزمون boundary | UNVERIFIED | Pending exact release evidence |
| G05.06 | P1 | lint/formatter و typecheck متناسب: JS/TS ESLint/Prettier، Python Ruff/Black، Go gofmt/vet، Rust clippy/rustfmt یا ابزار معادل | دستور واقعی و exit code | UNVERIFIED | Pending exact release evidence |
| G05.07 | P0 | CI با triggerهای امن push/PR، حداقل permissions، checkout بدون credentials persisted در صورت عدم نیاز، pin action به SHA کامل بررسی‌شده، بدون secrets برای کد PR ناشناس | YAML و Run ID مربوط به commit؛ GitHub Docs secure use | PASS | Existing full SHA pins retained; current public Ubuntu and Windows source QA succeeded. |
| G05.08 | P1 | CI ماتریس OS/runtime مورد ادعا، caching امن، timeout، logs و artifact بدون secret؛ آزمون skip غیرقابل‌تأیید واضح | actual job results؛ runner unavailable ≠ PASS | PASS | Pending exact release evidence |
| G05.09 | P1 | dependency lock، نسخه‌های غیرضروری حذف، audit (ابزار متناسب)، بررسی نگهداری و reachable vulnerabilities | dependency inventory و گزارش audit، نه ادعای صفر خطر | PARTIAL | Pending exact release evidence |
| G05.10 | P1 | Conventional Commits (`feat/fix/docs/test/refactor/chore`)، review تغییر و گیت PR منطبق با commit | PR/diff و review evidence | UNVERIFIED | Pending exact release evidence |
| G05.11 | P0 | عملکرد/امنیت/ایزولاسیون/سرعت فقط با benchmark واقعی؛ محیط، ورودی، نسخه و روش/محدودیت اعلام شود | raw measurement، تعداد نمونه، نه ادعای عمومی از fixture | PARTIAL | Pending exact release evidence |
| G05.12 | P1 | remote CI فقط در صورت مشاهده اجرای واقعی PASS؛ فایل workflow به معنی اجرای موفق نیست | URL run، commit، OS، job | PASS | Pending exact release evidence |
| G06.01 | P1 | CONTRIBUTING: محیط توسعه، فرایند Issue/PR، تست/lint، commit convention، محدودهٔ PR | راهنما قابل آزمایش | FAIL | Current public main adds CONTRIBUTING.md; uses authorized fixtures, tests and source-only limits. |
| G06.02 | P1 | Bug report: نسخه دقیق، OS، مراحل، expected/actual، خطای redacted، داده مصنوعی | Issue template | FAIL | Current public main adds bug report template with reproducible environment and safe data fields. |
| G06.03 | P1 | Feature request: مسئله، کاربر هدف، راه‌حل، جایگزین، معیار پذیرش و tradeoff | Issue template | FAIL | Current public main adds feature request template with problem, tradeoffs, acceptance and privacy/offline implications. |
| G06.04 | P1 | PR template: issue/diff، تست، مدارک، UI screenshot، امنیت/privacy/rights، rollback و docs | قالب PR | FAIL | Current public main contains a reviewed PR template; review on each candidate. |
| G06.05 | P2 | Labels قابل‌فهم: bug/enhancement/documentation/good first issue/help wanted/question، priority و area در صورت نیاز | labels واقعی و کاربرد | UNVERIFIED | Pending exact release evidence |
| G06.06 | P1 | Code of conduct با راه تماس معتبر و فرایند اجرای قابل انجام؛ Contributor Covenant تنها پس از انتخاب منبع/نسخه و attribution لازم | فایل و لینک | FAIL | Pending exact release evidence |
| G06.07 | P1 | Issue و PR باز triage؛ گزارش بازتولید/معیار بسته شدن واقعی؛ از بستن خودکار یا پاسخ جعلی خودداری | شماره issue، وضعیت، تصمیم | PARTIAL | Pending exact release evidence |
| G06.08 | P2 | Contributor credit واقعی با اختیار؛ هیچ user fake یا آمار دانلود به جای مشارکت‌کننده | تاریخچه معتبر و رضایت در صورت نیاز | UNVERIFIED | Pending exact release evidence |
| G07.01 | P0 | نسخه و release type دقیق: SemVer سازگار، RC/beta/alpha برچسب prerelease؛ git commit ↔ tag ↔ نسخه برنامه ↔ README/CHANGELOG/website | `git rev-parse`، متادیتا، SHA | PARTIAL | Pending exact release evidence |
| G07.02 | P0 | build از سورس پاک و exact commit با dependency/toolchain ثبت‌شده؛ خروجی ZIP/installer/portable/source از همان نسخه | build receipt و source hash | PARTIAL | Pending exact release evidence |
| G07.03 | P0 | تمام باینری/آرشیو قابل خواندن، CRC/size/path safe و فایل‌های موردانتظار؛ هیچ runtime secret و فایل اضافه شخصی | manifest، تست extraction و inventory | PARTIAL | Pending exact release evidence |
| G07.04 | P0 | فایل SHA256SUMS برای همه assetهای نهایی بعد از امضا؛ بررسی مستقل دانلود/کپی و match | hash exact file bytes، size، تاریخ | PASS | Pending exact release evidence |
| G07.05 | P0 | امضای معتبر ناشر در جایی که محصول به آن نیاز دارد (Windows Authenticode و timestamp/verify، متناسب با OS). هیچ self-signed را امضای عمومی نخوان؛ checksum فقط integrity است | خروجی verifier و chain/timestamp، digest بستهٔ نهایی | N/A | Pending exact release evidence |
| G07.06 | P1 | SBOM SPDX/CycloneDX، dependency/license manifest، provenance و attestation اگر امکان رایگان و مجاز | فایل SBOM و attestation verify؛ منشأ build نه تضمین امنیت | PARTIAL | Pending exact release evidence |
| G07.07 | P0 | Release Notes واقعی: Added/Fixed/Security/Breaking, migration، محدودیت‌ها، تست، OS، نوع امضا، دانلود معتبر، credits | تغییرات واقعی و لینک issue فقط اگر صحیح | PARTIAL | Pending exact release evidence |
| G07.08 | P0 | نصب پاک، upgrade از نسخه پشتیبانی‌شده، نگهداری داده، خروج/rollback/uninstall در محیط ایزوله؛ target واقعی در صورت ادعا | logs، screenshot، OS، exact hash | PARTIAL | Pending exact release evidence |
| G07.09 | P1 | صفحه دانلود/Website/Linktree و README نسخه درست؛ source-only از installer تفکیک؛ فایل‌ها و لینک‌ها با تگ match | HTTP و SHA، لینک مقصد واقعی | PASS | Pending exact release evidence |
| G07.10 | P0 | ابتدا Draft خصوصی/محلی و دریافت تأیید دقیق مالک بر نسخه، commit، فایل‌ها و کانال؛ سپس انتشار با مجوز، هرگز force tag یا overwrite تاریخی | تأیید + release receipt | PARTIAL | Pending exact release evidence |
| G07.11 | P1 | Immutable releases در صورت مناسب بودن و تأیید تنظیمات؛ همه assetها قبل از انتشار؛ اصلاح بعدی با release جدید یا گزارش روشن | setting/receipt و tag | UNVERIFIED | Pending exact release evidence |
| G07.12 | P0 | پس از انتشار فقط read-back: tag/commit، asset list، فایل دانلودشده/هش و صفحهٔ عمومی را دوباره بررسی؛ تفاوت را فوری گزارش کن | URL release و timestamp، اندازه/هش | PASS | Pending exact release evidence |
| G07.13 | P1 | برنامه rollback و گزارش بعد از انتشار، نگهداری نسخه قبلی، triage باگ و توقف تبلیغ نسخه معیوب | runbook و owner decision | PARTIAL | Pending exact release evidence |
| G08.01 | P0 | Secret scan سورس staged و archive قبل از انتشار؛ کلید، رمز، PII و دادهٔ واقعی خارج از repo و logs؛ fixture ساختگی | گزارش redacted و exclusions | UNVERIFIED | Pending exact release evidence |
| G08.02 | P0 | کمترین مجوز برای GitHub Actions/توکن/API؛ Secrets/GitHub environment تنها با نیاز، عدم چاپ مقادیر، عدم استفاده از حساب شخصی غیرضروری | policy و docs بدون مقادیر | PARTIAL | Pending exact release evidence |
| G08.03 | P1 | SECURITY.md نسخه‌های پشتیبانی‌شده، راه ارتباط محرمانه معتبر، فرایند گزارش و پاسخ واقع‌بینانه؛ private vulnerability reporting در صورت موجود/مجاز | فایل و وضعیت feature | UNVERIFIED | Pending exact release evidence |
| G08.04 | P1 | Dependency graph و Dependabot alerts در صورت دسترس؛ CodeQL/code/secret scanning و push protection مطابق پلن/visibility/شرایط؛ هیچ تنظیم پولی یا auto-PR بدون تأیید | وضعیت واقعی، گزارش audit و N/A دلیل | UNVERIFIED | Pending exact release evidence |
| G08.05 | P0 | تهدیدهای اصلی: ورودی غیرمعتبر، traversal/symlink/hardlink، injection، permissions، secrets، شبکه و concurrent writes بررسی متناسب با محصول | تست regression روی fixture بی‌آزار، نه ادعای sandbox | PARTIAL | Pending exact release evidence |
| G08.06 | P0 | داده‌های کاربر و سیاست حریم خصوصی، local/offline/cloud، clear consent، storage/encryption واقعی، retention، backup/delete/restore قابل کنترل | implementation evidence و آزمون مصنوعی؛ ادعا محدود | PARTIAL | Pending exact release evidence |
| G08.07 | P0 | در صورت vulnerability مهم، severity/exposure/reachability و mitigation شرح داده شود؛ false positive با دلیل، خطر حل‌نشده علنی به شکل مسئولانه و بدون افشای اطلاعات حساس | گزارش خصوصی و گیت انتشار | PARTIAL | Pending exact release evidence |
| G08.08 | P1 | فرآیند رخداد: محدودسازی و revoke/rotate مجاز، توقف release مرتبط، بررسی لاگ و credential owner؛ پاکسازی تاریخچه با backup/هماهنگی و مجوز جدا، نه دستور فوری destructive | incident plan؛ هیچ کلید واقعی در گزارش | UNVERIFIED | Pending exact release evidence |
| G08.09 | P1 | dependency pin/lock و بررسی منابع Action و artifact؛ attestation و SBOM در صورت کاربرد | CI YAML، manifest و receipt | PARTIAL | Pending exact release evidence |
| G08.10 | P0 | اگر پروژه Agent/VPN/sandbox ادعای قابلیت امنیتی دارد، اجرای واقعی متناسب و مستقل (با مجوز) لازم؛ unit/simulated/test-network != گواهی امنیت | actual execution + explicit threat limits | N/A | Pending exact release evidence |
| G09.01 | P1 | نصب ساده، Quickstartٔ عملی ترجیحاً زیر یک دقیقه اگر واقعاً قابل اندازه‌گیری؛ defaultهای امن، مسیر offline/online مشخص | زمان‌سنج واقعی، محیط و نتیجه | PARTIAL | Pending exact release evidence |
| G09.02 | P0 | core flow بدون crash و حفظ داده؛ restore/undo/rollback و destructive actions با تأیید | E2E actual شواهد | PARTIAL | Pending exact release evidence |
| G09.03 | P1 | خطای مفید: چه اتفاقی افتاده، دلیل قابل فهم و قدم اصلاح؛ secret/stack غیرضروری در UI نشت نکند | negative fixture و capture | PARTIAL | Pending exact release evidence |
| G09.04 | P1 | FA/EN، فونت کلمه در صورت مجوز و دسترسی (fallback مشخص)، RTL/LTR، keyboard focus، contrast و accessible labels | actual Chromium/native و سنجش contrast | PARTIAL | Pending exact release evidence |
| G09.05 | P1 | عملکرد responsiveness/DPI/multi-monitor و viewport برای پلتفرم‌های ادعاشده، عدم overflow؛ latency مستند با نمونه واقعی | تصویر و benchmark محیط | UNVERIFIED | Pending exact release evidence |
| G09.06 | P1 | دمو محلی یا عمومی واقعی (اگر دارد)، source-only vs binary صریح؛ محصول private با تصویر mockup مشخص | URL/سورس و نسخه | PASS | Pending exact release evidence |
| G09.07 | P2 | معرفی دوزبانه، cover، GIF/MP4 واقعی، لینک download، CTA مناسب کانال؛ محتوا برای Dribbble design-only بدون تبلیغ/لینک فروش | پکیج خصوصی و وضعیت انتشار | PARTIAL | Pending exact release evidence |
| G09.08 | P1 | بازخورد واقعی: هدف پنج تستر، issueهای قابل بازتولید و تصمیم اصلاح؛ بازدید/کلون/دانلود به عنوان کاربر یکتا گزارش نشود | بازخورد واقعی با اجازه، صفر در صورت نبود | FAIL | Pending exact release evidence |
| G10.01 | P0 | نسخه/commit/حقوق/شواهد/تست/asset/حریم خصوصی/امضا (در صورت کاربرد) تأیید شود؛ موارد نیازمند محیط واقعی باز باشد تا نتیجه دریافت شود. | شاهد تایید و گزارش واقعی | FAIL | Applicable P0 blockers still open; no new release approval. |
| G10.02 | P1 | README، About، topics، social preview، ساختار، docs، مثال‌ها، CI، lint، مشارکت، security، release notes و لینک‌ها مطابق بالا تکمیل؛ استثناها دلیل دارند. | شاهد تایید و گزارش واقعی | PARTIAL | Pending exact release evidence |
| G10.03 | P0 | checklist همان نسخه در `RELEASE_CHECKLIST.md` با فهرست شواهد و وضعیت مناسب ثبت شود؛ موارد ناقص یا unverified پنهان نشوند. | شاهد تایید و گزارش واقعی | PARTIAL | 95-control register and existing product checklist linked; exact release-specific review remains pending. |
| G10.04 | P0 | تأیید مشخص مالک قبل از انتشار؛ پس از انتشار read-back و هش دانلود. اصلاح تگ تاریخی یا حذف بدون مجوز جدا ممنوع. | شاهد تایید و گزارش واقعی | PARTIAL | Pending exact release evidence |
| G10.05 | P1 | ۲۴/۷۲ ساعت پس از انتشار، لینک/دانلود، Issueها و مشکل نصب بررسی شود؛ metrics واقعی به تفکیک پلتفرم. مرور هفتگی GitHub و بازخورد؛ بدون پست/پیام خودکار مگر مجوز مشخص. | شاهد تایید و گزارش واقعی | PARTIAL | Pending exact release evidence |

## Evidence receipt for each new candidate

- Candidate tag/commit, scope and artifact SHA-256:
- Environment/OS, toolchain/dependency versions, exact commands:
- Pass/fail/skip counts and links to public or appropriately sanitized logs:
- Installation/recovery or live-host verification, and known limits:
- Rights, dependency/security/privacy review, release approval and read-back verification:
