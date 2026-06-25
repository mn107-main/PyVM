    ORG 0x7C00

    MOV AX, 0x0003
    INT 0x10         ; set mode 3 (text)

    MOV AH, 0x02
    MOV BH, 0
    MOV DX, 0x0000
    INT 0x10         ; set cursor 0,0

    MOV AH, 0x09
    MOV AL, 'H'
    MOV BL, 0x1F     ; white on blue
    MOV BH, 0
    MOV CX, 1
    INT 0x10         ; write char

    MOV AH, 0x02
    MOV DL, 1
    INT 0x10         ; move cursor

    MOV AH, 0x09
    MOV AL, 'i'
    MOV BL, 0x1F
    MOV CX, 1
    INT 0x10

    HLT
