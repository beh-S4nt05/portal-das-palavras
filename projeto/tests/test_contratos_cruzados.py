"""Compatibilidade estrutural do frontend Retrofit, OpenAPI e rotas FastAPI."""
from pathlib import Path
import re
import yaml

ROOT=Path(__file__).resolve().parents[1]


def test_todas_rotas_retrofit_existem_no_openapi():
    kt=(ROOT/'android/data/src/main/kotlin/br/com/portaldaspalavras/data/remote/PortalApi.kt').read_text()
    api=yaml.safe_load((ROOT/'contracts/openapi.yaml').read_text())
    endpoints=re.findall(r'@(GET|POST)\("([^"\n]+)"\)',kt)
    assert len(endpoints)==8
    for method,url in endpoints:
        path='/'+url
        assert path in api['paths'], f'Contrato ausente para {method} {path}'
        assert method.lower() in api['paths'][path]


def test_preco_e_campos_do_cliente_estao_no_openapi():
    doc=yaml.safe_load((ROOT/'contracts/openapi.yaml').read_text())
    schema=doc['components']['schemas']
    assert {'balance','reserved','available','synced_at'}.issubset(schema['WalletResponse']['properties'])
    assert {'credits','price_cents','currency'}.issubset(schema['CreditPackage']['properties'])
    assert {'charged_credits','generation_id','state'}.issubset(schema['GenerationStatus']['properties'])
    assert {'code','message','request_id'}.issubset(schema['ApiError']['properties'])


def test_corpo_de_geracao_e_pacotes_sem_precos_no_cliente():
    kt=(ROOT/'android/data/src/main/kotlin/br/com/portaldaspalavras/data/remote/PortalApi.kt').read_text()
    assert '@Header("Idempotency-Key")' in kt
    assert '@SerialName("price_cents")' in kt
    # O cliente só informa product_id; preços e saldo são autoritativos no backend.
    checkout=kt.split('data class CriarCheckoutDto(')[1].split(')',1)[0]
    assert 'product_id' in checkout and 'preco' not in checkout.lower() and 'credits' not in checkout.lower()
