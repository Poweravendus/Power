#!/bin/bash
# after build_model.py: clean sheets (main) and build the client copy
set -e
cd "$(dirname "$0")"
python3 -I cleanup.py India_Power_Demand_Supply_Model.xlsx clean_main.xlsx main
python3 -I strip.py clean_main.xlsx s_clean.xlsx && rm -rf loc && mkdir loc && timeout 400 soffice --headless --calc --convert-to xlsx --outdir loc s_clean.xlsx >/dev/null 2>&1
# client copy paused (user, 22-Dec-26): python3 -I cleanup.py clean_main.xlsx client.xlsx client loc/s_clean.xlsx
# python3 -I client_post.py client.xlsx client2.xlsx
