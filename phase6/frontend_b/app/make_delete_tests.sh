# This script is used to create test files for the delete commands. 
# It uses the mk function defined in mk_test.sh to generate the input and expected output files for each test case.
source ./mk_test.sh

mk delete_success <<'EOF'
login
admin01
delete
deleteme
logout
--- terminal
Enter transaction: Enter username: Logged in as admin01.
Enter transaction: Enter username to delete: User deleteme deleted.
Enter transaction: Logged out.
Enter transaction: 
--- transactions
02 deleteme        FS 000020.00
00 admin01         AA 000500.00
EOF

mk delete_fail_1_not_admin <<'EOF'
login
fulluser
delete
logout
--- terminal
Enter transaction: Enter username: Logged in as fulluser.
Enter transaction: Error: Your account type is not permitted to do that.
Enter transaction: Logged out.
Enter transaction: 
--- transactions
00 fulluser        FS 000100.00
EOF

mk delete_fail_2_invalid_user <<'EOF'
login
admin01
delete
nobody
logout
--- terminal
Enter transaction: Enter username: Logged in as admin01.
Enter transaction: Enter username to delete: Error: No such user.
Enter transaction: Logged out.
Enter transaction: 
--- transactions
00 admin01         AA 000500.00
EOF

mk delete_fail_3_current_user <<'EOF'
login
admin01
delete
admin01
logout
--- terminal
Enter transaction: Enter username: Logged in as admin01.
Enter transaction: Enter username to delete: Error: You cannot delete the account you are logged in with.
Enter transaction: Logged out.
Enter transaction: 
--- transactions
00 admin01         AA 000500.00
EOF

mk delete_by_account_manager_success <<'EOF'
login
manager01
delete
deleteme
logout
--- terminal
Enter transaction: Enter username: Logged in as manager01.
Enter transaction: Enter username to delete: User deleteme deleted.
Enter transaction: Logged out.
Enter transaction: 
--- transactions
02 deleteme        FS 000020.00
00 manager01       AM 000300.00
EOF

mk delete_by_account_manager_account_manager <<'EOF'
login
manager01
create
newmanager
account-manager
delete
newmanager
logout
--- terminal
Enter transaction: Enter username: Logged in as manager01.
Enter transaction: Enter new username: Enter account type (admin, full-standard, buy-standard, sell-standard, account-manager): User newmanager created.
Enter transaction: Enter username to delete: User newmanager deleted.
Enter transaction: Logged out.
Enter transaction: 
--- transactions
01 newmanager      AM 000000.00
02 newmanager      AM 000000.00
00 manager01       AM 000300.00
EOF

mk delete_fail_4_account_manager_cannot_delete_admin <<'EOF'
login
manager01
delete
sysadmin
logout
--- terminal
Enter transaction: Enter username: Logged in as manager01.
Enter transaction: Enter username to delete: Error: Account managers cannot delete admin accounts.
Enter transaction: Logged out.
Enter transaction: 
--- transactions
00 manager01       AM 000300.00
EOF
