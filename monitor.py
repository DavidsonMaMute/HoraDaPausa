import ctypes
import time

from config import (
    INTERVALO_ATIVIDADE,
    TEMPO_AVISO,
    TEMPO_INTERFERENCIA,
    TEMPO_PAUSA,
    TEMPO_INATIVIDADE
)

class Monitor:
    def __init__(self):
        self.tempo_atividade = 0
        self.ultima_verificacao = time.time()
        self.etapa = "monitorando"

    def obter_tempo_inativo(self):
        """
        Retorna quantos segundos o usuario está sem
        utilizar teclado ou mouse.
        """

        class LASTINPUTINFO (ctypes.Structure):
            _fields_ = [
                ("cbSize", ctypes.c_uint),
                ("dwTime", ctypes.c_uint)
            ]

        info = LASTINPUTINFO()
        info.cbSize = ctypes.sizeof(LASTINPUTINFO)

        ctypes.windll.user32.GetLastInputInfo(
            ctypes.byref(info)
        )

        agora = ctypes.windll.kernel32.GetTickCount()

        return (agora - info.dwTime) / 1000

    def atualizar(self):
        """
        Atualiza o tempo de atividade e identifica
        quando cada etapa deve começar
        """

        agora = time.time()

        delta = agora - self.ultima_verificacao
        self.ultima_verificacao = agora

        tempo_inativo = self.obter_tempo_inativo()

        if tempo_inativo < TEMPO_INATIVIDADE:
            if self.etapa == "monitorando":
                self.tempo_atividade += delta

        if self.etapa == "monitorando":

            if self.tempo_atividade >= INTERVALO_ATIVIDADE - TEMPO_AVISO:
                self.etapa = "aviso"
                return "aviso"
        elif self.etapa == "aviso"    :

            if self.tempo_atividade >= INTERVALO_ATIVIDADE:
                self.etapa = "interferencia"
                return "interferencia"

        return self.etapa

    def iniciar_interferencia(self):
        self.etapa = "interferencia"
        self.inicio_interferencia = time.time()

    def verificar_interferencia(self):
        if time.time() - self.inicio_interferencia >= TEMPO_INTERFERENCIA:
            self.etapa = "pausa"
            return "pausa"
        
        return "interferencia"

    def iniciar_pausa(self):
        self.etapa = "pausa"
        self.inicio_pausa = time.time()

    def verificar_pausa(self):

        if time.time() - self.inicio_pausa >= TEMPO_PAUSA:
            self.tempo_atividade = 0
            self.etapa = "monitorando"
            return "monitorando"

        return "pausa"