; CPU test - verifies basic instructions work
    ORG 0x7C00

    MOV AX, 0x1234
    MOV BX, 0x5678
    ADD AX, BX
    CMP AX, 0x68AC
    JZ add_ok
    HLT
add_ok:

    MOV AX, 0x1234
    MOV BX, 0x0001
    SUB AX, BX
    CMP AX, 0x1233
    JZ sub_ok
    HLT
sub_ok:

    MOV AX, 0x00FF
    MOV BX, 0xFF00
    AND AX, BX
    CMP AX, 0x0000
    JZ and_ok
    HLT
and_ok:

    MOV AX, 0x00FF
    MOV BX, 0xFF00
    OR AX, BX
    CMP AX, 0xFFFF
    JZ or_ok
    HLT
or_ok:

    MOV AX, 0x00FF
    MOV BX, 0xFF00
    XOR AX, BX
    CMP AX, 0xFFFF
    JZ xor_ok
    HLT
xor_ok:

    MOV AX, 0x0001
    PUSH AX
    POP BX
    CMP AX, BX
    JZ push_pop_ok
    HLT
push_pop_ok:

    MOV AX, 0x0005
    DEC AX
    CMP AX, 0x0004
    JZ dec_ok
    HLT
dec_ok:

    MOV AX, 0x0004
    INC AX
    CMP AX, 0x0005
    JZ inc_ok
    HLT
inc_ok:

    MOV AX, 0x0041
    MOV AH, 0x0E
    INT 0x10        ; print 'A'

    HLT
