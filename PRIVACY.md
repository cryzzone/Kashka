# KashkaPub — политика конфиденциальности / Privacy Policy

## Русский

Политика относится к публичному боту KashkaPub в Discord (ID приложения `1586863357439516704`), которым управляет `cryzzone`. У независимых копий бота могут быть другие правила.

### Какие данные обрабатывает бот

- **Сообщения и команды.** Бот получает события из доступных ему каналов сервера и проверяет команды, упоминания и настройки канала. В разрешённых каналах он может обрабатывать обычные сообщения без упоминания, чтобы распознать своё имя или иногда вступить в разговор. Личные сообщения бот не обрабатывает.
- **Контекст.** Для продолжения разговора бот держит в оперативной памяти до восьми пар «сообщение — ответ» отдельно для каждого пользователя и канала. После 15 минут бездействия этот контекст перестаёт использоваться и очищается при последующей обработке запросов. Недавние ответы Кашки в канале помогают избегать повторов.
- **Настройки и статистика.** Бот использует ID пользователя, сервера и канала для настроек, ограничения спама и распределения нагрузки. В панели управления разработчику доступны названия серверов и каналов, число участников, режимы, счётчики запросов, ошибки и ограничения. Настройки каналов, запреты внешней обработки и заданные лимиты хранятся на диске до изменения или удаления. Когда бот получает уведомление о выходе с сервера, он удаляет список разрешённых каналов этого сервера.

### Где формируется ответ

Ответ может формироваться на сервере разработчика или на его дополнительном компьютере. Второй компьютер получает текст и до восьми предыдущих пар реплик без отдельных полей с Discord ID.

После уведомления или включения внешней обработки текст обращения и случайный код беседы могут передаваться стороннему серверу `kashka.annydot200.ru` для генерации ответа. Код действует до 15 минут. Срок хранения сообщений на стороннем сервере неизвестен. Сам текст может содержать имена, упоминания и другие личные данные. Не отправляй секреты.

### Как управлять данными

- В команде `/external` выбери «Отключить», чтобы запретить будущую передачу своих запросов на сторонний сервер во всём Discord. Это не удаляет уже переданные данные.
- В разрешённом канале упомяни бота и напиши `@KashkaPub /reset`, чтобы сбросить свой контекст в этом канале. Сообщения в Discord останутся на месте.
- Чтобы запросить доступ, исправление или удаление данных, напиши `cryzzone` в личные сообщения Discord с соответствующего аккаунта. Укажи, что нужно сделать, и при необходимости назови сервер и канал. Не публикуй личные данные в GitHub Issues.

## English

This policy covers the public KashkaPub Discord bot (application ID `1586863357439516704`) operated by `cryzzone`. Independently hosted copies may follow different policies.

### Data and purposes

- **Messages and commands.** The bot receives events from accessible server channels and checks commands, mentions and channel settings. In enabled channels it may process messages without a mention to recognize its name or occasionally join a conversation. It ignores direct messages.
- **Context.** To continue a conversation, the bot keeps up to eight message and reply pairs in memory per user and channel. After 15 minutes of inactivity this context falls out of use and is cleared during subsequent request processing. Recent bot replies in the channel help avoid repetition.
- **Settings and statistics.** The bot uses user, server and channel IDs to apply settings, prevent spam and manage traffic. The developer dashboard shows server and channel names, member counts, modes, request counts, errors and limits. Channel settings, external processing opt-outs and configured limits remain on disk until changed or removed. When the bot receives a server removal event, it deletes that server's channel allowlist.

### Where replies are generated

The developer's server or an additional computer operated by the developer may generate replies. The additional computer receives the text and up to eight previous message and reply pairs without separate Discord ID fields.

After a notice or when you enable external processing, your request text and a random conversation code may be sent to a third-party server at `kashka.annydot200.ru` to generate a reply. The code lasts up to 15 minutes. The third party's message retention period is unknown. The text itself may contain names, mentions or other personal data. Do not send secrets.

### Your controls

- Choose “Отключить” (Disable) in `/external` to stop future transfers of your requests to the third-party server across Discord. This does not erase previously transferred data.
- Mention the bot and type `@KashkaPub /reset` in an enabled channel to reset your context there. Messages in Discord remain visible.
- To request access, correction or deletion, send a Discord direct message to `cryzzone` from the account concerned. Describe your request and identify the server and channel if relevant. Do not post personal data in GitHub Issues.
