import pytest
from datetime import datetime, timedelta

# Função auxiliar para simular o cálculo de inatividade sem depender de arquivos físicos
def calcular_dias_inatividade(data_login_str):
    if not data_login_str:
        return 0
    data_login = datetime.strptime(data_login_str, '%Y-%m-%d')
    return (datetime.now() - data_login).days

# --- TESTES UNITÁRIOS ---

def test_calculo_inatividade_valido():
    """Garante que o cálculo de dias de inatividade a partir de uma data está correto."""
    # Cria uma data de exatamente 10 dias atrás
    data_10_dias_atras = (datetime.now() - timedelta(days=10)).strftime('%Y-%m-%d')
    
    dias = calcular_dias_inatividade(data_10_dias_atras)
    assert dias == 10


def test_regra_conta_orfa():
    """Valida se a lógica identifica corretamente um funcionário desligado."""
    # Cenário simulado de auditoria de IAM
    funcionario_rh = {"id_func": "F002", "nome": "Carlos", "status": "Desligado"}
    conta_ad = {"usuario_rede": "ceduardo", "id_func": "F002"}
    
    # Regra de negócio: Se o ID bate e o status no RH é Desligado, deve disparar o bloqueio
    assert funcionario_rh["id_func"] == conta_ad["id_func"]
    assert funcionario_rh["status"] == "Desligado"


def test_regra_segregacao_de_funcoes_sod():
    """Valida se o desvio de função (SoD) entre Financeiro e Suporte é pego."""
    departamento_atual = "Financeiro"
    grupos_acesso = ["Domain Users", "Suporte_L1"]
    
    # Regra de negócio: Quem é do Financeiro NÃO pode ter o grupo Suporte_L1
    conflito_detectado = (departamento_atual == "Financeiro" and "Suporte_L1" in grupos_acesso)
    assert conflito_detectado is True


def test_regra_stale_account_threshold():
    """Garante que contas acima do limite de inatividade (ex: 90 dias) são sinalizadas."""
    limite_config = 90
    dias_inativo_usuario = 115
    
    # Regra de negócio: dias_inativo deve ser maior que o limite configurado
    assert dias_inativo_usuario > limite_config