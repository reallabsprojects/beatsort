# Release notes - 0.5.0-rc.5+source.1

- Fix a Windows copy-plan failure when a local destination is named with an 8.3 short alias: compare canonical destination and candidate paths, retaining existing reparse, hash and collision checks.
- New deterministic alias-normalization regression and copy error details make future failures diagnosable.
- Native Windows 10: actual short alias previously copied 0, fixed copy 1, undo removed only the copied file; original remained. Core 19 passed, one symlink privilege skip; Linux 20/20; Node 6/6 and JS syntax checks passed on both. Hosted Windows CI for RC5 is pending.
- Authored code/docs MIT only; identity, fonts, media, installer, FFmpeg and model weights excluded. No new installer, acoustic genre accuracy, signing or native GUI regression claimed.

## فارسی
در RC5 مقایسه مسیر مقصد با مسیر استاندارد ویندوز اصلاح شد. در آزمون واقعی مسیر کوتاه، نسخه قبلی صفر فایل کپی کرد و نسخه اصلاح‌شده یک فایل را کپی کرد؛ بازگردانی فقط نسخه کپی را حذف کرد. آزمون ابری ویندوز هنوز در انتظار است. این انتشار فقط سورس است.

## Historical RC4+source.1 notes
# Release notes — 0.5.0-rc.4+source.1

This code-only packaging revision derives from the exact private RC4 source SHA-256:
7a5d7037d13bd90eb5e695a4873b217f98e39c3b1fd3b0936899c7edbca474cb.

- RC4 dedicated responsive playback lane; previous RC3 metadata conflict/Unicode BPM handling.
- Pin reviewed setuptools 84.1.0 in Windows developer QA lock.
- MIT authored code/docs only; remove all official artwork, image payloads, design exports, branded icons and font embedding; neutral text controls replace visual assets.
- Native title and source CLI report the distinct public-source revision. Source default data/profile separate from private installer.
- External FFmpeg only; no binary or model redistribution and no protected-source downloader. Installation can require separate dependencies.

Evidence from exact branded private RC4: 30 backend passes, one skip, six JS passes, 18 Qt viewports, 300 metadata-only silent files correctly grouped; 300 copy hashes matched, undo retained altered output and originals untouched; clean RC4 Sandbox install passed. These are not real-music acoustic classifier results and do not certify a public binary. The source edition uses generic controls and separately passed the Windows source suite, 18 Qt viewport cases, theme toggle, exact hash-preserving silent fixture copy and external-runtime entry self-test. See QA-SOURCE.md. No published tag or release is implied.

## فارسی
این نسخهٔ سورس از RC4 جدا شده است؛ لوگو و تصاویر رسمی و فونت‌های تجاری حذف شده‌اند، مجوز کد و مستندات MIT است و نصاب یا وابستگی باینری همراه آن نیست. نسخهٔ قبلی در سند QA جداگانه ثبت شده و این نسخه ادعای دقت ژانر روی ترک‌های واقعی ندارد.

