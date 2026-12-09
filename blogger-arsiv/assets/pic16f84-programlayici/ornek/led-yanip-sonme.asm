; ============================================================
;  led-yanip-sonme.asm
;  PIC16F84A - 4 MHz XT - RB0'a bagli LED'i yakip sondurur
;  Derleyici : MPASM (MPLAB X) veya GPASM
;  Cikti     : led-yanip-sonme.hex
;
;  Not: Programlayici bu kaynaktan uretilen .hex dosyasini
;  PIC'in program bellegine yazar. Kaynak dosya tek basina
;  PIC'e yuklenmez.
; ============================================================

        LIST    p=16F84A
        #include <p16f84a.inc>

        __CONFIG _CP_OFF & _WDT_OFF & _PWRTE_ON & _XT_OSC

sayac1  EQU     0x0C
sayac2  EQU     0x0D
sayac3  EQU     0x0E

        ORG     0x0000
        goto    basla

        ORG     0x0004
        retfie

basla
        bsf     STATUS, RP0       ; Bank 1'e gec
        movlw   b'00000000'
        movwf   TRISB             ; PORTB'nin tamami cikis
        bcf     STATUS, RP0       ; Bank 0'a don
        clrf    PORTB             ; tum cikislar 0

dongu
        bsf     PORTB, 0          ; RB0 = 1, LED yanar
        call    gecikme
        bcf     PORTB, 0          ; RB0 = 0, LED soner
        call    gecikme
        goto    dongu

; --- ic ice uc dongu: 4 MHz'de yaklasik 1,8 saniye ---
gecikme
        movlw   0xFF
        movwf   sayac1
g1
        movlw   0xFF
        movwf   sayac2
g2
        movlw   0x07
        movwf   sayac3
g3
        decfsz  sayac3, f
        goto    g3
        decfsz  sayac2, f
        goto    g2
        decfsz  sayac1, f
        goto    g1
        return

        END
