# Bancos relacionais de referência

**Android:** `android_schema_reference.sql` define 18 tabelas em 3FN e índices. É um **DDL de referência**, não um banco já importado pelo Room. A implementação em `android/data` contém inicialmente só as tabelas de notas/revisões; outras DAOs deverão ser adicionadas com migrações sem destruição.

**Servidor:** `backend_postgres_reference.sql` define identidade, saldo, lançamentos, compras, gerações e cotas. Ainda não existe migração Alembic nem transação PostgreSQL executada. Saldos financeiros precisam de travas/controle de concorrência e razão imutável.

As revisões locais de notas são append-only no fluxo normal. O aplicativo deverá criar novo número de revisão para cada salvamento confirmado; a exclusão de nota é lógica (`deleted_at`), não remoção física. Exportações precisam incluir versão/formato e prevenir corrupção na escrita.
