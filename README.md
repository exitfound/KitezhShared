# KitezhShared

Открытые материалы канала [twitch.tv/exitfound](https://twitch.tv/exitfound). Сайт: https://exitfound.github.io/KitezhShared/

| Что | Где |
|---|---|
| Карта бота: команды, лимиты и паузы по статусу зрителя | [сайт](https://exitfound.github.io/KitezhShared/bot-map/), `bot-map/`; числа в `numbers.js` пишет `task pages` из репозитория бота, руками его не править |
| Privacy policy расширений KitezhRoll и KitezhRollScreen | [сайт](https://exitfound.github.io/KitezhShared/privacy-policy.html), `privacy-policy.docx` |
| Условия использования расширений | [сайт](https://exitfound.github.io/KitezhShared/terms-of-use.html) |
| Страница расширений Twitch «Китеж Roll» | [пример без эфира и с ним](https://exitfound.github.io/KitezhShared/kitezh-roll/extension/panel.html?demo=1), `kitezh-roll/extension/` |
| Логотип, значок, картинка каталога, скриншоты | `kitezh-roll/images/` |
| Скрипты, которыми нарисованы кристалл, Китеж на дне и картинки | `kitezh-roll/art/` |
| Схема сил игры: картинка, исходники и как её собрать | [`kitezh-roll/scheme/`](kitezh-roll/scheme/) |

## Нарисовать картинки заново

Нужны Python 3 и Playwright для Node.js.

```bash
cd kitezh-roll/art
python3 console.py ../images
PW=$(node -p "require.resolve('playwright')") node shot.cjs build/j6.json
```

Город рисует `city.py`, кристалл – `base.py`.

## Права

© 2026 exitfound, все права защищены: копировать и использовать содержимое без письменного разрешения нельзя, подробно – в [LICENSE](LICENSE).

Шрифты Alegreya Sans, Alegreya Sans SC и Cormorant – по лицензии SIL OFL, тексты лицензий лежат рядом с ними.
