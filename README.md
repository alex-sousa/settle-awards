# Settle Awards

Catálogo público de cinema para o Settle. Coleta semanal às segundas, 09h23 UTC. Use Actions → Settle Awards → Run workflow para atualizar manualmente.

O coletor consulta o [Wikidata](https://www.wikidata.org/) (CC0) por categoria. Exige ano da premiação ou cerimônia e identificador TMDB do filme. A cobertura depende do preenchimento desses dados. Uma categoria sem resultados preserva os registros anteriores na janela de dez anos. Correções ou retiradas podem exigir revisão manual do histórico.

O arquivo index.json registra revisão, horário UTC em milissegundos, quantidade e categorias sem resposta válida. O arquivo films.json contém a mesma revisão e linhas com índice de categoria (a partir de zero), ano, vitória (1) ou indicação (0), título e ID TMDB. A ordem de categories.json é permanente.

Para testar localmente, use Python 3.10 ou superior e rode python3 -m unittest e python3 collect.py. O fluxo utiliza apenas o token temporário do GitHub Actions para gravar os dois JSONs. Não publique chaves pessoais ou pacotes da TV.
