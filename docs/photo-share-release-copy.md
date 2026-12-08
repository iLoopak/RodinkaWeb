# Marketing release gate: photo sharing

The photo-sharing section already has copy in all five languages in `pro_planning_copy.py`.
It is intentionally off in the generated site. The two existing Pro helpers do not depend on it.

Before changing `PHOTO_SHARE_MARKETING_ENABLED` to `True`, verify the public iOS and Android versions,
their release flags, the actual user flow and the privacy declarations in both stores.
If only one platform is released, make the supported platform explicit before enabling the copy.
If manual photo sharing goes live without AI, adapt the copy to omit just the AI part.
Do not imply that iOS automatically opens Rodinka from its share sheet, or that a user needs Pro to
create a manual draft. Keep the distinction between local OCR and optional AI processing of edited
text. The AI app interface languages are Czech, Slovak and English.

After verifying release availability: regenerate with `python3 generate_site.py`, run the validators
and review the generated pricing pages. Do not enable the gate just because an internal build is available.
