# Exemplos de Uso

## Conexão com SQL Server

```python
with SQLServerDB(
    driver=driver,
    server=server,
    database=database,
    username=username,
    password=password
) as db:

    resultado = db.execute_query(
        "SELECT TOP 10 * FROM CLIENTES"
    )

    print(resultado)
```

### Resultado Esperado

```text
[(1, 'Cliente A'), (2, 'Cliente B'), ...]
```

---

## Conexão com PostgreSQL

```python
with PostgreSQLDB(
    host=host,
    port=porta,
    database=database,
    username=username,
    password=password
) as db:

    versao = db.execute_query(
        "SELECT version()",
        fetch='one'
    )

    print(versao)
```

### Resultado Esperado

```text
('PostgreSQL 17.x ...',)
```

---

## Consultar um Registro

```python
cliente = db.execute_query(
    """
    SELECT *
      FROM clientes
     WHERE id = %s
    """,
    (1,),
    fetch='one'
)

print(cliente)
```

---

## Consultar Vários Registros

```python
clientes = db.execute_query(
    """
    SELECT *
      FROM clientes
    """,
    fetch='all'
)

for cliente in clientes:
    print(cliente)
```

---

## Consultar com Descrição das Colunas

```python
dados, descricao = db.execute_query(
    """
    SELECT *
      FROM clientes
    """,
    fetch='all',
    return_description=True
)

print(descricao)
print(dados)
```

---

## Executar INSERT

```python
linhas = db.execute(
    """
    INSERT INTO clientes
    (
        nome,
        email
    )
    VALUES
    (
        %s,
        %s
    )
    """,
    (
        'Alan Teixeira',
        'alan@email.com'
    )
)

print(f"Linhas afetadas: {linhas}")
```

---

## Executar UPDATE

```python
linhas = db.execute(
    """
    UPDATE clientes
       SET nome = %s
     WHERE id = %s
    """,
    (
        'Alan Teixeira Atualizado',
        1
    )
)

print(f"Linhas afetadas: {linhas}")
```

---

## Executar DELETE

```python
linhas = db.execute(
    """
    DELETE
      FROM clientes
     WHERE id = %s
    """,
    (1,)
)

print(f"Linhas afetadas: {linhas}")
```

---

## Executar Procedure com Retorno

### SQL Server

```python
resultado = db.execute_scalar(
    """
    EXEC PROC_XML_AVERBACAO_NDD_RCV
         @filial = ?,
         @serie = ?,
         @codigo = ?
    """,
    (
        33,
        'M',
        25299
    )
)

print(resultado)
```

---

## Executar Procedure sem Retorno

```python
db.execute(
    """
    EXEC PROC_PROCESSAR_AVERBACAO
         @filial = ?,
         @codigo = ?
    """,
    (
        33,
        25299
    )
)
```

---

## Fechamento Automático da Conexão

A utilização do bloco `with` garante que a conexão será encerrada automaticamente, mesmo em caso de erro.

```python
with PostgreSQLDB(...) as db:
    resultado = db.execute_query(
        "SELECT version()",
        fetch='one'
    )
```

Equivale a:

```python
db = PostgreSQLDB(...)

try:
    db.open_connection()

    resultado = db.execute_query(
        "SELECT version()",
        fetch='one'
    )

finally:
    db.close_connection()
```
