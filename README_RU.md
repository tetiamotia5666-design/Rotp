# SetHome для Folia 26.2

## Требования
- Java 25
- Gradle 9.1+ (если Gradle Wrapper ещё не создан)
- Folia 26.2

## Сборка
1. Распакуй проект.
2. Запусти `build.bat`.
3. После успешной сборки возьми JAR из `build/libs/`.
4. Перемести JAR в `plugins/` на сервере Folia.
5. Перезапусти сервер.

## Команды
/sethome [имя]
/home [имя]
/delhome [имя]
/homes

По умолчанию имя дома `home`.
