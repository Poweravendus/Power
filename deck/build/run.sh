set -e
cd /tmp/claude-0/s/853880844290/scratchpad/deck; rm -rf out; cp -r work out
python3 build/map.py out
[ -f build/factsheet.py ] && python3 build/factsheet.py out
python3 build/swap.py out
python3 build/slide2.py out
python3 build/slide3.py out
python3 build/slide21map.py out
python3 build/slide4.py out
python3 build/slide7.py out
python3 build/slide8.py out
python3 build/slide9.py out
python3 build/slide10.py out
(cd out && rm -f ../v.pptx && zip -qXrDy ../v.pptx .)
python3 build/charts.py v.pptx
python3 build/charts4.py v.pptx
python3 build/tables.py v.pptx
python3 build/table7.py v.pptx
python3 build/table8.py v.pptx
python3 build/table9.py v.pptx
python3 build/table10.py v.pptx
python3 build/sotp.py v.pptx
python3 build/asset.py v.pptx
python3 build/rationale.py v.pptx
python3 build/proj.py v.pptx
python3 build/prepost.py v.pptx
python3 build/valsum.py v.pptx
python3 build/finsum.py v.pptx
python3 build/recohist.py v.pptx
python3 build/frontpage.py v.pptx
python3 /root/.claude/skills/synced/593953b5-e569-4bc3-b4b6-3872b98e3292_8cf91ca0-2d35-4644-8101-30affa8a602c/pptx/scripts/office/soffice.py --headless --convert-to pdf v.pptx >/dev/null 2>&1
rm -f v-*.jpg; pdftoppm -jpeg -r 130 v.pdf v; ls v-*.jpg
