from app.models.acesso import Perfil, Permissao, Usuario, perfis_permissoes
from app.models.equipamentos import Equipamento, Leitura, TipoEquipamento
from app.models.manutencao import (
    CicloPreventivo,
    Manutencao,
    ManutencaoItem,
    PlanoCobertura,
    PlanoPreventivo,
    manutencao_planos,
)
from app.models.sistema import Auditoria, Importacao, Parametro