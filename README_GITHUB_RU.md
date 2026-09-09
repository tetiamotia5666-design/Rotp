# SetHome Folia 26.2 — сборка через GitHub Actions

Локально ничего собирать не нужно.

1. Создай GitHub repository.
2. Загрузи в него содержимое этой папки.
3. Открой вкладку Actions.
4. Выбери `Build SetHome`.
5. Нажми `Run workflow`.
6. После успешной сборки открой запуск workflow.
7. Внизу страницы скачай artifact `SetHome-Folia-26.2-JAR`.
8. Внутри будет готовый `.jar`.
9. Загрузи `.jar` на Folia-сервер в `/home/container/plugins/`.

Workflow сам использует Java 25 и Gradle 9.1 на GitHub-hosted runner.
