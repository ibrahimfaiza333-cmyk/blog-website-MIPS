

.data

# ---- User Database ----
user_count:     .word 3

# User 1 - Admin
u1_name:        .asciiz "admin"
                .space 15
u1_hash:        .word 0x5f
u1_role:        .word 2
u1_banned:      .word 0

# User 2 - Regular User
u2_name:        .asciiz "faiza"
                .space 15
u2_hash:        .word 0x7b
u2_role:        .word 1
u2_banned:      .word 0

# User 3 - Regular User
u3_name:        .asciiz "aleeza"
                .space 15
u3_hash:        .word 0x5
u3_role:        .word 1
u3_banned:      .word 0

# ---- Post Database ----
post_count:     .word 2

p1_title:       .asciiz "Welcome to Blog!"
                .space 14
p1_content:     .asciiz "This is our first MIPS blog post."
                .space 67
p1_author:      .asciiz "admin"
                .space 15
p1_deleted:     .word 0

p2_title:       .asciiz "COAL Project Tips"
                .space 13
p2_content:     .asciiz "Always comment your assembly code!"
                .space 66
p2_author:      .asciiz "faiza"
                .space 15
p2_deleted:     .word 0

# Post 3 - empty slot for new post
p3_title:       .space 31
p3_content:     .space 101
p3_author:      .space 21
p3_deleted:     .word 1

# ---- Login State ----
current_user:   .space 20
current_role:   .word 0
login_attempts: .word 0
max_attempts:   .word 3
is_locked:      .word 0

# ---- System Messages ----
msg_welcome:    .asciiz "=== MIPS Blog System ===\n"
msg_login_ok:   .asciiz "LOGIN_SUCCESS"
msg_login_fail: .asciiz "LOGIN_FAILED"
msg_locked:     .asciiz "ACCOUNT_LOCKED"
msg_banned:     .asciiz "USER_BANNED"
msg_no_perm:    .asciiz "NO_PERMISSION"
msg_post_ok:    .asciiz "POST_SUCCESS"
msg_del_ok:     .asciiz "DELETE_SUCCESS"
msg_not_found:  .asciiz "NOT_FOUND"
msg_separator:  .asciiz "---"
msg_newline:    .asciiz "\n"

# ---- Input Buffers ----
input_cmd:      .space 20
input_arg1:     .space 30
input_arg2:     .space 100
input_arg3:     .space 20

# ---- Temp ----
temp_hash:      .word 0
temp_role:      .word 0

.text
.globl main

main:
    li $v0, 4
    la $a0, msg_welcome
    syscall

    li $t0, 0
    sw $t0, current_role

cmd_loop:
    li $v0, 8
    la $a0, input_cmd
    li $a1, 20
    syscall

    la $a0, input_cmd
    jal strip_newline

    la $a0, input_cmd

    la $a1, cmd_login
    jal str_compare
    beq $v0, $zero, do_login

    la $a1, cmd_logout
    jal str_compare
    beq $v0, $zero, do_logout

    la $a1, cmd_create
    jal str_compare
    beq $v0, $zero, do_create

    la $a1, cmd_view
    jal str_compare
    beq $v0, $zero, do_view

    la $a1, cmd_delete
    jal str_compare
    beq $v0, $zero, do_delete

    la $a1, cmd_search
    jal str_compare
    beq $v0, $zero, do_search

    la $a1, cmd_whoami
    jal str_compare
    beq $v0, $zero, do_whoami

    la $a1, cmd_ban
    jal str_compare
    beq $v0, $zero, do_ban

    la $a1, cmd_exit
    jal str_compare
    beq $v0, $zero, do_exit

    j cmd_loop

.data
cmd_login:  .asciiz "LOGIN"
cmd_logout: .asciiz "LOGOUT"
cmd_create: .asciiz "CREATE"
cmd_view:   .asciiz "VIEW"
cmd_delete: .asciiz "DELETE"
cmd_search: .asciiz "SEARCH"
cmd_whoami: .asciiz "WHOAMI"
cmd_ban:    .asciiz "BAN"
cmd_exit:   .asciiz "EXIT"

.text

# ============================================================
# DO_LOGIN
# ============================================================
do_login:
    lw $t0, is_locked
    bne $t0, $zero, login_locked

    li $v0, 8
    la $a0, input_arg1
    li $a1, 30
    syscall
    la $a0, input_arg1
    jal strip_newline

    li $v0, 8
    la $a0, input_arg2
    li $a1, 100
    syscall
    la $a0, input_arg2
    jal strip_newline

    la $a0, input_arg2
    jal xor_hash
    sw $v0, temp_hash

    la $a0, input_arg1
    la $a1, u1_name
    jal str_compare
    bne $v0, $zero, check_u2

    lw $t1, u1_banned
    bne $t1, $zero, login_banned
    lw $t2, temp_hash
    lw $t3, u1_hash
    bne $t2, $t3, login_fail
    lw $t4, u1_role
    sw $t4, current_role
    la $a0, current_user
    la $a1, u1_name
    jal str_copy
    j login_success

check_u2:
    la $a0, input_arg1
    la $a1, u2_name
    jal str_compare
    bne $v0, $zero, check_u3

    lw $t1, u2_banned
    bne $t1, $zero, login_banned
    lw $t2, temp_hash
    lw $t3, u2_hash
    bne $t2, $t3, login_fail
    lw $t4, u2_role
    sw $t4, current_role
    la $a0, current_user
    la $a1, u2_name
    jal str_copy
    j login_success

check_u3:
    la $a0, input_arg1
    la $a1, u3_name
    jal str_compare
    bne $v0, $zero, login_fail

    lw $t1, u3_banned
    bne $t1, $zero, login_banned
    lw $t2, temp_hash
    lw $t3, u3_hash
    bne $t2, $t3, login_fail
    lw $t4, u3_role
    sw $t4, current_role
    la $a0, current_user
    la $a1, u3_name
    jal str_copy
    j login_success

login_success:
    li $t0, 0
    sw $t0, login_attempts
    li $v0, 4
    la $a0, msg_login_ok
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

login_fail:
    lw $t0, login_attempts
    addi $t0, $t0, 1
    sw $t0, login_attempts
    lw $t1, max_attempts
    bge $t0, $t1, trigger_lockout
    li $v0, 4
    la $a0, msg_login_fail
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

trigger_lockout:
    li $t0, 1
    sw $t0, is_locked
    li $v0, 4
    la $a0, msg_locked
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

login_locked:
    li $v0, 4
    la $a0, msg_locked
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

login_banned:
    li $v0, 4
    la $a0, msg_banned
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

# ============================================================
# DO_LOGOUT
# ============================================================
do_logout:
    li $t0, 0
    sw $t0, current_role
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

# ============================================================
# DO_WHOAMI
# ============================================================
do_whoami:
    li $v0, 4
    la $a0, current_user
    syscall
    li $v0, 4
    la $a0, msg_separator
    syscall
    lw $t0, current_role
    li $v0, 1
    move $a0, $t0
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

# ============================================================
# DO_CREATE - saves to p3 slot
# ============================================================
do_create:
    lw $t0, current_role
    li $t1, 1
    blt $t0, $t1, create_no_perm

    # Read title
    li $v0, 8
    la $a0, input_arg1
    li $a1, 30
    syscall
    la $a0, input_arg1
    jal strip_newline

    # Read content
    li $v0, 8
    la $a0, input_arg2
    li $a1, 100
    syscall
    la $a0, input_arg2
    jal strip_newline

    # Copy title -> p3_title
    la $a0, p3_title
    la $a1, input_arg1
    jal str_copy

    # Copy content -> p3_content
    la $a0, p3_content
    la $a1, input_arg2
    jal str_copy

    # Copy current_user -> p3_author
    la $a0, p3_author
    la $a1, current_user
    jal str_copy

    # Mark p3 as not deleted
    li $t0, 0
    sw $t0, p3_deleted

    li $v0, 4
    la $a0, msg_post_ok
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

create_no_perm:
    li $v0, 4
    la $a0, msg_no_perm
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

# ============================================================
# DO_VIEW - shows p1, p2, p3
# ============================================================
do_view:
    # Post 1
    lw $t0, p1_deleted
    bne $t0, $zero, view_p2
    li $v0, 4
    la $a0, p1_title
    syscall
    li $v0, 4
    la $a0, msg_separator
    syscall
    li $v0, 4
    la $a0, p1_content
    syscall
    li $v0, 4
    la $a0, msg_separator
    syscall
    li $v0, 4
    la $a0, p1_author
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall

view_p2:
    lw $t0, p2_deleted
    bne $t0, $zero, view_p3
    li $v0, 4
    la $a0, p2_title
    syscall
    li $v0, 4
    la $a0, msg_separator
    syscall
    li $v0, 4
    la $a0, p2_content
    syscall
    li $v0, 4
    la $a0, msg_separator
    syscall
    li $v0, 4
    la $a0, p2_author
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall

view_p3:
    lw $t0, p3_deleted
    bne $t0, $zero, view_done
    li $v0, 4
    la $a0, p3_title
    syscall
    li $v0, 4
    la $a0, msg_separator
    syscall
    li $v0, 4
    la $a0, p3_content
    syscall
    li $v0, 4
    la $a0, msg_separator
    syscall
    li $v0, 4
    la $a0, p3_author
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall

view_done:
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

# ============================================================
# DO_DELETE - handles p1, p2, p3
# ============================================================
do_delete:
    lw $t0, current_role
    beqz $t0, delete_no_perm

    li $v0, 8
    la $a0, input_arg1
    li $a1, 30
    syscall
    la $a0, input_arg1
    jal strip_newline

    # Check p1
    la $a0, input_arg1
    la $a1, p1_title
    jal str_compare
    bne $v0, $zero, del_check_p2

    lw $t0, current_role
    li $t1, 2
    beq $t0, $t1, del_p1_ok
    la $a0, current_user
    la $a1, p1_author
    jal str_compare
    bne $v0, $zero, delete_no_perm

del_p1_ok:
    li $t0, 1
    sw $t0, p1_deleted
    li $v0, 4
    la $a0, msg_del_ok
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

del_check_p2:
    la $a0, input_arg1
    la $a1, p2_title
    jal str_compare
    bne $v0, $zero, del_check_p3

    lw $t0, current_role
    li $t1, 2
    beq $t0, $t1, del_p2_ok
    la $a0, current_user
    la $a1, p2_author
    jal str_compare
    bne $v0, $zero, delete_no_perm

del_p2_ok:
    li $t0, 1
    sw $t0, p2_deleted
    li $v0, 4
    la $a0, msg_del_ok
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

del_check_p3:
    la $a0, input_arg1
    la $a1, p3_title
    jal str_compare
    bne $v0, $zero, delete_not_found

    lw $t0, current_role
    li $t1, 2
    beq $t0, $t1, del_p3_ok
    la $a0, current_user
    la $a1, p3_author
    jal str_compare
    bne $v0, $zero, delete_no_perm

del_p3_ok:
    li $t0, 1
    sw $t0, p3_deleted
    li $v0, 4
    la $a0, msg_del_ok
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

delete_no_perm:
    li $v0, 4
    la $a0, msg_no_perm
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

delete_not_found:
    li $v0, 4
    la $a0, msg_not_found
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

# ============================================================
# DO_SEARCH - searches p1, p2, p3
# ============================================================
do_search:
    li $v0, 8
    la $a0, input_arg1
    li $a1, 30
    syscall
    la $a0, input_arg1
    jal strip_newline

    lw $t0, p1_deleted
    bne $t0, $zero, search_p2
    la $a0, p1_title
    la $a1, input_arg1
    jal str_contains
    beqz $v0, search_p2
    li $v0, 4
    la $a0, p1_title
    syscall
    li $v0, 4
    la $a0, msg_separator
    syscall
    li $v0, 4
    la $a0, p1_author
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall

search_p2:
    lw $t0, p2_deleted
    bne $t0, $zero, search_p3
    la $a0, p2_title
    la $a1, input_arg1
    jal str_contains
    beqz $v0, search_p3
    li $v0, 4
    la $a0, p2_title
    syscall
    li $v0, 4
    la $a0, msg_separator
    syscall
    li $v0, 4
    la $a0, p2_author
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall

search_p3:
    lw $t0, p3_deleted
    bne $t0, $zero, search_done
    la $a0, p3_title
    la $a1, input_arg1
    jal str_contains
    beqz $v0, search_done
    li $v0, 4
    la $a0, p3_title
    syscall
    li $v0, 4
    la $a0, msg_separator
    syscall
    li $v0, 4
    la $a0, p3_author
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall

search_done:
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

# ============================================================
# DO_BAN
# ============================================================
do_ban:
    lw $t0, current_role
    li $t1, 2
    bne $t0, $t1, ban_no_perm

    li $v0, 8
    la $a0, input_arg1
    li $a1, 20
    syscall
    la $a0, input_arg1
    jal strip_newline

    la $a0, input_arg1
    la $a1, u2_name
    jal str_compare
    bne $v0, $zero, ban_check_u3
    li $t0, 1
    sw $t0, u2_banned
    li $v0, 4
    la $a0, msg_del_ok
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

ban_check_u3:
    la $a0, input_arg1
    la $a1, u3_name
    jal str_compare
    bne $v0, $zero, ban_not_found
    li $t0, 1
    sw $t0, u3_banned
    li $v0, 4
    la $a0, msg_del_ok
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

ban_no_perm:
    li $v0, 4
    la $a0, msg_no_perm
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

ban_not_found:
    li $v0, 4
    la $a0, msg_not_found
    syscall
    li $v0, 4
    la $a0, msg_newline
    syscall
    j cmd_loop

# ============================================================
# DO_EXIT
# ============================================================
do_exit:
    li $v0, 10
    syscall

# ============================================================
# SUBROUTINE: xor_hash
# ============================================================
xor_hash:
    li $v0, 0
    li $t0, 0x5A
xor_loop:
    lb $t1, 0($a0)
    beqz $t1, xor_done
    xor $t1, $t1, $t0
    xor $v0, $v0, $t1
    addi $a0, $a0, 1
    j xor_loop
xor_done:
    jr $ra

# ============================================================
# SUBROUTINE: str_compare
# ============================================================
str_compare:
    li $v0, 0
sc_loop:
    lb $t0, 0($a0)
    lb $t1, 0($a1)
    bne $t0, $t1, sc_not_equal
    beqz $t0, sc_equal
    addi $a0, $a0, 1
    addi $a1, $a1, 1
    j sc_loop
sc_equal:
    li $v0, 0
    jr $ra
sc_not_equal:
    li $v0, 1
    jr $ra

# ============================================================
# SUBROUTINE: str_copy
# ============================================================
str_copy:
sc2_loop:
    lb $t0, 0($a1)
    sb $t0, 0($a0)
    beqz $t0, sc2_done
    addi $a0, $a0, 1
    addi $a1, $a1, 1
    j sc2_loop
sc2_done:
    jr $ra

# ============================================================
# SUBROUTINE: strip_newline
# ============================================================
strip_newline:
sn_loop:
    lb $t0, 0($a0)
    beqz $t0, sn_done
    li $t1, 10
    bne $t0, $t1, sn_next
    sb $zero, 0($a0)
    jr $ra
sn_next:
    addi $a0, $a0, 1
    j sn_loop
sn_done:
    jr $ra

# ============================================================
# SUBROUTINE: str_contains
# ============================================================
str_contains:
    move $t5, $a0
    move $t6, $a1
contain_outer:
    lb $t0, 0($t5)
    beqz $t0, contain_fail
    move $a0, $t5
    move $a1, $t6
contain_inner:
    lb $t1, 0($a1)
    beqz $t1, contain_found
    lb $t2, 0($a0)
    bne $t1, $t2, contain_next
    addi $a0, $a0, 1
    addi $a1, $a1, 1
    j contain_inner
contain_next:
    addi $t5, $t5, 1
    move $a1, $t6
    j contain_outer
contain_found:
    li $v0, 1
    jr $ra
contain_fail:
    li $v0, 0
    jr $ra