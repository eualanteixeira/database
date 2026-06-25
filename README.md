# Database Helper

Biblioteca para acesso ao SQL Server e PostgreSQL utilizando uma interface única para execução de consultas e comandos SQL.

---

# Recursos

- Suporte ao SQL Server (pyodbc)
- Suporte ao PostgreSQL (psycopg)
- Gerenciamento automático de conexão (`with`)
- SELECT
- INSERT
- UPDATE
- DELETE
- Procedures
- Execução em lote
- Commit e Rollback automáticos
- Tratamento centralizado de exceções

---

# Bancos suportados

| Banco | Driver |
|--------|--------|
| SQL Server | pyodbc |
| PostgreSQL | psycopg |

---

# Abrindo uma conexão

## SQL Server

```python
from database import SQLServerDB

with SQLServerDB(
    driver=driver,
    server=server,
    database=database,
    username=username,
    password=password
) as db:

    ...
```

---

## PostgreSQL

```python
from database import PostgreSQLDB

with PostgreSQLDB(
    host=host,
    port=port,
    database=database,
    username=username,
    password=password
) as db:

    ...
```

O uso do `with` garante que a conexão seja fechada automaticamente, mesmo em caso de exceção.

---

# Quando usar cada método?

| Método | Utilização | Retorno |
|---------|------------|----------|
| `execute_query()` | Consultas SELECT | Um registro (`fetch='one'`), vários registros (`fetch='all'`) ou `None` |
| `execute()` | INSERT, UPDATE, DELETE, EXEC e comandos DDL | Quantidade de registros afetados (`rowcount`) |
| `execute_many()` | Execução em lote da mesma instrução SQL | Quantidade de registros afetados (`rowcount`) |
| `execute_scalar()` | Consultas ou procedures que retornam apenas a primeira linha do resultado | Primeira linha (`fetchone()`) ou `None` |

---

# Fluxo de decisão

```text
Precisa consultar dados?
│
├── Sim
│   │
│   ├── A consulta pode retornar vários registros?
│   │       │
│   │       └── execute_query()
│   │
│   └── Precisa apenas da primeira linha?
│           │
│           └── execute_scalar()
│
└── Não
    │
    ├── Vai executar o mesmo comando para vários registros?
    │       │
    │       └── execute_many()
    │
    └── Apenas um comando?
            │
            └── execute()
```

---

# execute_query()

Utilizado para consultas (`SELECT`).

## Buscar apenas um registro

```python
usuario = db.execute_query(
    """
    SELECT *
    FROM usuarios
    WHERE id = %s
    """,
    (1,),
    fetch="one"
)
```

---

## Buscar vários registros

```python
usuarios = db.execute_query(
    """
    SELECT *
    FROM usuarios
    """,
    fetch="all"
)
```

---

## Obtendo o nome das colunas

```python
resultado, description = db.execute_query(
    query,
    fetch="all",
    return_description=True
)

columns = [col[0] for col in description]

dados = [
    dict(zip(columns, row))
    for row in resultado
]
```

Resultado:

```python
[
    {
        "ID": 1,
        "NOME": "Alan"
    }
]
```

---

# execute()

Utilizado para comandos que alteram dados.

Pode ser utilizado para:

- INSERT
- UPDATE
- DELETE
- EXEC
- CREATE
- ALTER
- DROP

## INSERT

```python
db.execute(
    """
    INSERT INTO usuarios(nome)
    VALUES(%s)
    """,
    ("Alan",)
)
```

---

## UPDATE

```python
db.execute(
    """
    UPDATE usuarios
       SET nome=%s
     WHERE id=%s
    """,
    ("João", 1)
)
```

---

## DELETE

```python
db.execute(
    """
    DELETE
    FROM usuarios
    WHERE id=%s
    """,
    (1,)
)
```

---

## Procedure sem retorno

```python
db.execute(
    """
    EXEC PROC_PROCESSAR_DOCUMENTO ?, ?
    """,
    (1, "M")
)
```

---

# execute_many()

Utilizado quando o mesmo comando SQL será executado diversas vezes com parâmetros diferentes.

Ideal para processamento em lote.

## INSERT em lote

```python
valores = [
    ("Alan", 30),
    ("Maria", 25),
    ("João", 40)
]

db.execute_many(
    """
    INSERT INTO usuarios
    (
        nome,
        idade
    )
    VALUES
    (
        %s,%s
    )
    """,
    valores
)
```

Também pode ser utilizado para UPDATE ou DELETE em lote quando a estrutura da consulta é a mesma.

---

# execute_scalar()

Utilize este método quando precisar apenas da primeira linha retornada pela consulta ou procedure.

Internamente é utilizado:

```python
cursor.fetchone()
```

## Exemplo

```python
versao = db.execute_scalar(
    """
    SELECT version()
    """
)

print(versao[0])
```

---

## Procedure com retorno

```python
resultado = db.execute_scalar(
    """
    EXEC PROC_OBTER_PROTOCOLO ?, ?
    """,
    (1, "ABC")
)

print(resultado)
```

---

## Buscar um único registro

```python
usuario = db.execute_scalar(
    """
    SELECT id,
           nome
      FROM usuarios
     WHERE id = %s
    """,
    (1,)
)

print(usuario)
```

> Caso a consulta retorne mais de uma linha, apenas a primeira será retornada.

---

# Placeholders

Os placeholders variam conforme o banco utilizado.

## SQL Server (pyodbc)

Utilize:

```sql
?
```

Exemplo:

```python
db.execute(
    """
    DELETE
    FROM usuarios
    WHERE id = ?
    """,
    (1,)
)
```

---

## PostgreSQL (psycopg)

Utilize:

```sql
%s
```

Exemplo:

```python
db.execute(
    """
    DELETE
    FROM usuarios
    WHERE id = %s
    """,
    (1,)
)
```

---

# Trabalhando com cláusula IN

Quando precisar utilizar uma lista de valores em uma cláusula `IN`, monte apenas os placeholders dinamicamente.

Exemplo:

```python
ids = [1, 2, 3]

placeholders = ",".join(["?"] * len(ids))

query = f"""
DELETE
FROM usuarios
WHERE id IN ({placeholders})
"""

db.execute(
    query,
    tuple(ids)
)
```

Neste caso, o uso de `f-string` é seguro, pois apenas os placeholders (`?`) são inseridos dinamicamente. Os valores continuam sendo enviados de forma parametrizada.

---

# Commit e Rollback

Os métodos:

- `execute()`
- `execute_many()`
- `execute_scalar()`

realizam automaticamente:

- Commit em caso de sucesso.
- Rollback em caso de erro.

Não é necessário executar:

```python
connection.commit()
```

manualmente.

---

# Tratamento de exceções

A biblioteca disponibiliza exceções específicas para facilitar o tratamento de erros.

```python
from database import (
    DatabaseConnectionError,
    DatabaseQueryError
)

try:

    ...

except DatabaseConnectionError as e:

    print(e)

except DatabaseQueryError as e:

    print(e)
```

---

# Boas práticas

- Utilize sempre consultas parametrizadas.
- Nunca concatene valores diretamente na SQL utilizando `f-string`.
- Utilize `execute_many()` para processamento em lote.
- Utilize `execute_query()` exclusivamente para consultas (`SELECT`).
- Utilize `execute_scalar()` quando apenas a primeira linha do resultado for necessária.
- Utilize `with` para gerenciamento automático da conexão.
- Sempre utilize placeholders (`?` no SQL Server e `%s` no PostgreSQL).
- Feche conexões apenas quando não estiver utilizando o Context Manager.

---

# Estrutura recomendada

```python
with SQLServerDB(...) as db:

    resultado = db.execute_query(
        """
        SELECT *
        FROM usuarios
        """
    )

    for usuario in resultado:

        print(usuario)
```
