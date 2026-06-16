import json
import logging
import os
from datetime import datetime

# Configuração do Logging Corporativo
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[
        logging.FileHandler("identity_reaper.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

def carregar_config():
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logging.critical(f"Erro fatal ao carregar 'config.json': {e}")
        raise

def carregar_dados(config):
    try:
        with open(config['CAMINHO_RH'], 'r', encoding='utf-8') as f:
            rh = json.load(f)
        with open(config['CAMINHO_AD'], 'r', encoding='utf-8') as f:
            ad = json.load(f)
        return rh, ad
    except Exception as e:
        logging.error(f"Erro ao ler bases de dados parametrizadas: {e}")
        raise

def gerar_relatorio_html(alertas, caminho_saida):
    """Gera um relatório HTML responsivo, limpo e profissional para gestores."""
    linhas_tabela = ""
    for alerta in alertas:
        # Define classe CSS baseada na criticidade
        classe_status = "perigo" if "🚨" in alerta['tipo'] else "alerta"
        linhas_tabela += f"""
        <tr class="{classe_status}">
            <td><strong>{alerta['tipo']}</strong></td>
            <td>{alerta['usuario']}</td>
            <td>{alerta['descricao']}</td>
        </tr>
        """
        
    html_template = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <title>Relatório Executivo de Governança - IAM</title>
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f6f9; color: #333; margin: 40px; }}
            h2 {{ color: #1a202c; border-bottom: 2px solid #cbd5e1; padding-bottom: 10px; }}
            .card {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); margin-bottom: 20px; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
            th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #e2e8f0; }}
            th {{ background-color: #1e293b; color: white; }}
            tr.perigo {{ background-color: #fee2e2; color: #991b1b; }}
            tr.alerta {{ background-color: #fef3c7; color: #92400e; }}
            .footer {{ margin-top: 30px; font-size: 0.85em; color: #64748b; }}
        </style>
    </head>
    <body>
        <div class="card">
            <h2>💀 IdentityReaper - Relatório de Auditoria de Identidades</h2>
            <p><strong>Data de Execução:</strong> {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</p>
            <p><strong>Status do Ambiente:</strong> {len(alertas)} vulnerabilidades ativas encontradas.</p>
            
            <table>
                <thead>
                    <tr>
                        <th>Criticidade / Tipo</th>
                        <th>Identidade Afetada</th>
                        <th>Detalhamento do Risco</th>
                    </tr>
                </thead>
                <tbody>
                    {linhas_tabela if linhas_tabela else "<tr><td colspan='3'>Nenhum desvio de conformidade detectado. Ambiente seguro.</td></tr>"}
                </tbody>
            </table>
        </div>
        <div class="footer">Gerado automaticamente pelo motor automatizado AuthShield / IdentityReaper Enterprise.</div>
    </body>
    </html>
    """
    try:
        with open(caminho_saida, 'w', encoding='utf-8') as f:
            f.write(html_template)
        logging.info(f"[PÁGINA WEB] Relatório gerencial compilado com sucesso em '{caminho_saida}'.")
    except Exception as e:
        logging.error(f"Erro ao exportar relatório em HTML: {e}")

def executar_auditoria():
    config = carregar_config()
    try:
        base_rh, base_ad = carregar_dados(config)
    except Exception:
        logging.critical("Auditoria abortada.")
        return

    dicionario_rh = {funcionario['id_func']: funcionario for funcionario in base_rh}
    alertas_relatorio = []
    acoes_mitigacao = []
    
    data_atual = datetime.now()
    limite_inatividade = config['STALE_DAYS_THRESHOLD']

    logging.info("=" * 60)
    logging.info("💀 IDENTITY REAPER ENTERPRISE v2.0 [LOG INICIADO]")
    logging.info("=" * 60)

    for conta in base_ad:
        id_func = conta.get('id_func')
        usuario = conta.get('usuario_rede', 'Desconhecido')
        grupos = conta.get('grupos_acesso', [])
        data_login_str = conta.get('ult_login_data')

        if not id_func:
            continue

        # Cálculo dinâmico de dias de inatividade (Melhoria 4)
        dias_inativo = 0
        if data_login_str:
            try:
                data_login = datetime.strptime(data_login_str, '%Y-%m-%d')
                dias_inativo = (data_atual - data_login).days
            except ValueError:
                logging.error(f"Formato de data inválido para o usuário {usuario}: {data_login_str}")

        # 1. Checagem de Contas Órfãs
        if id_func in dicionario_rh:
            funcionario = dicionario_rh[id_func]
            
            if funcionario.get('status') == 'Desligado':
                logging.error(f"[CONTA ÓRFÃ] {usuario} ativo no AD, mas desligado no RH!")
                
                alertas_relatorio.append({
                    "tipo": "🚨 CONTA ÓRFÃ (ALTA)",
                    "usuario": usuario,
                    "descricao": "Usuário continua com credenciais ativas nos sistemas operacionais mesmo após desligamento corporativo formal."
                })
                acoes_mitigacao.append({
                    "timestamp_auditoria": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    "usuario": usuario,
                    "id_func": id_func,
                    "acao_obrigatoria": "SUSPEND_ACCOUNT",
                    "motivo": "Funcionário desligado da corporação",
                    "remover_grupos": grupos
                })
                continue

            # 2. Checagem de Conflito de Interesse (SoD)
            depto_atual = funcionario.get('departamento')
            if depto_atual == 'Financeiro' and 'Suporte_L1' in grupos:
                logging.warning(f"[DESVIO DE FUNÇÃO] {usuario} no Financeiro com privilégio de Suporte!")
                
                alertas_relatorio.append({
                    "tipo": "⚠️ CONFLITO DE INTERESSE (MÉDIA)",
                    "usuario": usuario,
                    "descricao": f"Privilégios residuais acumulados após migração de cargo. Usuário atua no setor {depto_atual} mas mantém acesso ao grupo Suporte_L1."
                })
                acoes_mitigacao.append({
                    "timestamp_auditoria": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    "usuario": usuario,
                    "id_func": id_func,
                    "acao_obrigatoria": "REVOKE_PRIVILEGES",
                    "motivo": "Conflito de Segregação de Funções",
                    "remover_grupos": ["Suporte_L1"]
                })

        # 3. Checagem de Contas Inativas por Tempo Limite Parametrizado
        if dias_inativo > limite_inatividade:
            logging.warning(f"[STALE ACCOUNT] {usuario} inativo há {dias_inativo} dias!")
            
            alertas_relatorio.append({
                "tipo": "⚠️ CONTA INATIVA (MÉDIA)",
                "usuario": usuario,
                "descricao": f"Conta sem autenticação válida identificada há {dias_inativo} dias. Violação do limite estabelecido de {limite_inatividade} dias."
            })
            acoes_mitigacao.append({
                "timestamp_auditoria": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "usuario": usuario,
                "id_func": id_func,
                "acao_obrigatoria": "DISABLE_INACTIVE_ACCOUNT",
                "motivo": f"Inatividade prolongada de hardware ({dias_inativo} dias)",
                "remover_grupos": []
            })

    # Escrita das saídas finais
    if acoes_mitigacao:
        with open(config['ORDENS_MITIGACAO'], 'w', encoding='utf-8') as f:
            json.dump(acoes_mitigacao, f, indent=2, ensure_ascii=False)
            
    gerar_relatorio_html(alertas_relatorio, config['RELATORIO_HTML'])
    logging.info("=" * 60)

if __name__ == "__main__":
    executar_auditoria()