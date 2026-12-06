#!/usr/bin/env bash
# make_sessions.sh - writes the Front End sessions for the five days of the Weekly run
# (CSCI 3060U Phase 6, Group 15). Day 1 starts from phase6/daily_example/input.
# Each session file holds exactly what one user types, one line per prompt: login ... logout.
#
# Usage (from the repository root; Git Bash on Windows):
#   bash phase6/weekly/make_sessions.sh
# Then run the week:
#   bash phase6/scripts/weekly.sh phase6/weekly phase6/daily_example/input

set -eu
WEEK=$(cd "$(dirname "$0")" && pwd)
rm -rf "$WEEK"/day?/sessions

session() {    # session <day> <file name> <typed line>...
    mkdir -p "$WEEK/$1/sessions"
    printf '%s\n' "${@:3}" > "$WEEK/$1/sessions/$2.txt"
}

# Day 1: new accounts and listings, first purchases, an account manager (AM) session
session day1 01_admin01_create_addcredit login admin01 create gamer1 full-standard create shopkeep sell-standard addcredit 40.00 pooruser logout
session day1 02_seller01_sell login seller01 sell "Hollow Knight" 14.99 sell Terraria 9.99 logout
session day1 03_buyer01_buy login buyer01 buy Spiderman seller01 buy Celeste admin01 listcollections logout
session day1 04_manager01_create_refund login manager01 create helper1 buy-standard refund buyer01 seller01 5.00 listaccounts logout
session day1 05_fulluser_addcredit_search login fulluser addcredit 25.00 search Ha logout

# Day 2: Day 1's new users log in, Day 1's listings can be bought, AM uses admin-style addcredit
session day2 01_manager01_addcredit_denied login manager01 addcredit 150.00 gamer1 addcredit 30.00 helper1 buy sell logout
session day2 02_gamer1_sell login gamer1 sell "Stardew Valley" 12.50 logout
session day2 03_buyer01_buy_new_listing login buyer01 buy "Hollow Knight" seller01 logout
session day2 04_shopkeep_sell login shopkeep sell Factorio 30.00 sell "Portal 2" 9.99 logout

# Day 3: conflicting sessions; the Back End must reject the second purchase and the second create
session day3 01_gamer1_buy login gamer1 buy Factorio shopkeep buy Terraria seller01 logout
session day3 02_helper1_buy login helper1 buy "Portal 2" shopkeep buy "Stardew Valley" gamer1 logout
session day3 03_helper1_buy_again login helper1 buy Hades seller01 logout
session day3 04_admin01_create_newbie login admin01 create newbie buy-standard logout
session day3 05_sysadmin_create_newbie_delete login sysadmin create newbie sell-standard delete deleteme logout

# Day 4: AM limits (no admin create or delete), AM creates an AM, AM refund, per-session credit limit
session day4 01_manager01_am_rules login manager01 create boss2 admin create manager02 account-manager delete sysadmin refund helper1 shopkeep 9.99 logout
session day4 02_fulluser_buy_sell login fulluser buy Factorio shopkeep sell "Hades II" 29.99 logout
session day4 03_admin01_credit_limit login admin01 addcredit 1000.00 newbie addcredit 1.00 newbie logout
session day4 04_pooruser_buy_list login pooruser buy Spiderman seller01 listgames logout

# Day 5: AM deletes a standard user, Day 4's listing is bought, refund, list and search
session day5 01_manager01_delete login manager01 delete helper1 buy logout
session day5 02_newbie_buy login newbie buy "Hades II" fulluser buy Minecraft fulluser logout
session day5 03_gamer1_buy_search login gamer1 buy Hades seller01 search Ha listcollections logout
session day5 04_sysadmin_refund_list login sysadmin refund newbie fulluser 20.00 listaccounts logout

echo "Wrote the sessions for day1 ... day5 in $WEEK"