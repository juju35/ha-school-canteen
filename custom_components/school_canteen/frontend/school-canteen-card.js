/*
 * School Canteen card: today's and tomorrow's school lunch side by side, and the week.
 * Served by the school_canteen integration (https://github.com/juju35/ha-school-canteen).
 */
const SCHOOL_CANTEEN_CARD_VERSION = '1.5.0';

// UI strings, one entry per language (course names and labels included).
const STRINGS = {
  "en": { title: "Canteen", lunch_today: "Lunch today", no_lunch_today: "No lunch today", today: "Today", tomorrow: "Tomorrow", next_week: "Next week", this_week: "This week", week_grid: "Week grid", no_lunch: "No lunch served", off: "Off", no_menu: "No menu published yet", expand: "Show the full card", starter: "Starter", main: "Main course", side: "Side dish", dairy: "Dairy", dessert: "Dessert", snack: "Snack", organic: "Organic", local: "Local", french_meat: "French meat", sustainable: "Sustainable", vegetarian: "Vegetarian", seasonal: "Seasonal", eu: "EU", entity: "Today's lunch sensor", title_opt: "Title", show_week: "Show the week", show_snack: "Show the snack", animations: "Animations", illustration_theme: "Illustration", auto: "Follow the theme", day: "Day", night: "Night", not_found: "Entity not found: {entity}", no_entity: "Add a school with the School Canteen integration first" },
  "fr": { title: "Cantine", lunch_today: "Déjeuner aujourd'hui", no_lunch_today: "Pas de cantine aujourd'hui", today: "Aujourd'hui", tomorrow: "Demain", next_week: "Semaine prochaine", this_week: "Cette semaine", week_grid: "Grille de la semaine", no_lunch: "Pas de repas servi", off: "Fermé", no_menu: "Aucun menu publié", expand: "Afficher la carte complète", starter: "Entrée", main: "Plat", side: "Accompagnement", dairy: "Laitage", dessert: "Dessert", snack: "Goûter", organic: "Bio", local: "Local", french_meat: "Viande française", sustainable: "Durable", vegetarian: "Végétarien", seasonal: "De saison", eu: "UE", entity: "Capteur du déjeuner du jour", title_opt: "Titre", show_week: "Afficher la semaine", show_snack: "Afficher le goûter", animations: "Animations", illustration_theme: "Illustration", auto: "Suivre le thème", day: "Jour", night: "Nuit", not_found: "Entité introuvable : {entity}", no_entity: "Ajoutez d'abord une école avec l'intégration School Canteen" },
  "de": { title: "Kantine", lunch_today: "Mittagessen heute", no_lunch_today: "Heute kein Mittagessen", today: "Heute", tomorrow: "Morgen", next_week: "Nächste Woche", this_week: "Diese Woche", week_grid: "Wochenübersicht", no_lunch: "Kein Mittagessen", off: "Geschlossen", no_menu: "Noch kein Menü veröffentlicht", expand: "Vollständige Karte anzeigen", starter: "Vorspeise", main: "Hauptgericht", side: "Beilage", dairy: "Milchprodukt", dessert: "Dessert", snack: "Snack", organic: "Bio", local: "Regional", french_meat: "Französisches Fleisch", sustainable: "Nachhaltig", vegetarian: "Vegetarisch", seasonal: "Saisonal", eu: "EU", entity: "Sensor für heutiges Mittagessen", title_opt: "Titel", show_week: "Woche anzeigen", show_snack: "Snack anzeigen", animations: "Animationen", illustration_theme: "Illustration", auto: "Dem Design folgen", day: "Tag", night: "Nacht", not_found: "Entität nicht gefunden: {entity}", no_entity: "Füge zuerst eine Schule mit der Integration School Canteen hinzu" },
  "es": { title: "Comedor", lunch_today: "Almuerzo hoy", no_lunch_today: "Hoy no hay comedor", today: "Hoy", tomorrow: "Mañana", next_week: "La próxima semana", this_week: "Esta semana", week_grid: "Cuadrícula semanal", no_lunch: "Sin almuerzo", off: "Cerrado", no_menu: "Aún no hay menú publicado", expand: "Mostrar la tarjeta completa", starter: "Entrante", main: "Plato principal", side: "Guarnición", dairy: "Lácteo", dessert: "Postre", snack: "Merienda", organic: "Ecológico", local: "Local", french_meat: "Carne francesa", sustainable: "Sostenible", vegetarian: "Vegetariano", seasonal: "De temporada", eu: "UE", entity: "Sensor del almuerzo de hoy", title_opt: "Título", show_week: "Mostrar la semana", show_snack: "Mostrar la merienda", animations: "Animaciones", illustration_theme: "Ilustración", auto: "Seguir el tema", day: "Día", night: "Noche", not_found: "Entidad no encontrada: {entity}", no_entity: "Añade primero una escuela con la integración School Canteen" },
  "it": { title: "Mensa", lunch_today: "Pranzo oggi", no_lunch_today: "Oggi niente mensa", today: "Oggi", tomorrow: "Domani", next_week: "La prossima settimana", this_week: "Questa settimana", week_grid: "Griglia settimanale", no_lunch: "Nessun pranzo", off: "Chiuso", no_menu: "Nessun menu pubblicato", expand: "Mostra la scheda completa", starter: "Antipasto", main: "Piatto principale", side: "Contorno", dairy: "Latticino", dessert: "Dessert", snack: "Merenda", organic: "Biologico", local: "Locale", french_meat: "Carne francese", sustainable: "Sostenibile", vegetarian: "Vegetariano", seasonal: "Di stagione", eu: "UE", entity: "Sensore del pranzo di oggi", title_opt: "Titolo", show_week: "Mostra la settimana", show_snack: "Mostra la merenda", animations: "Animazioni", illustration_theme: "Illustrazione", auto: "Segui il tema", day: "Giorno", night: "Notte", not_found: "Entità non trovata: {entity}", no_entity: "Aggiungi prima una scuola con l'integrazione School Canteen" },
  "nl": { title: "Kantine", lunch_today: "Lunch vandaag", no_lunch_today: "Vandaag geen lunch", today: "Vandaag", tomorrow: "Morgen", next_week: "Volgende week", this_week: "Deze week", week_grid: "Weekoverzicht", no_lunch: "Geen lunch", off: "Gesloten", no_menu: "Nog geen menu gepubliceerd", expand: "Volledige kaart tonen", starter: "Voorgerecht", main: "Hoofdgerecht", side: "Bijgerecht", dairy: "Zuivel", dessert: "Dessert", snack: "Snack", organic: "Biologisch", local: "Lokaal", french_meat: "Frans vlees", sustainable: "Duurzaam", vegetarian: "Vegetarisch", seasonal: "Seizoensgebonden", eu: "EU", entity: "Sensor lunch van vandaag", title_opt: "Titel", show_week: "Week tonen", show_snack: "Snack tonen", animations: "Animaties", illustration_theme: "Illustratie", auto: "Thema volgen", day: "Dag", night: "Nacht", not_found: "Entiteit niet gevonden: {entity}", no_entity: "Voeg eerst een school toe met de integratie School Canteen" },
  "pt": { title: "Cantina", lunch_today: "Almoço hoje", no_lunch_today: "Hoje não há cantina", today: "Hoje", tomorrow: "Amanhã", next_week: "Próxima semana", this_week: "Esta semana", week_grid: "Grelha da semana", no_lunch: "Sem almoço", off: "Fechado", no_menu: "Ainda sem ementa publicada", expand: "Mostrar o cartão completo", starter: "Entrada", main: "Prato principal", side: "Acompanhamento", dairy: "Lacticínio", dessert: "Sobremesa", snack: "Lanche", organic: "Biológico", local: "Local", french_meat: "Carne francesa", sustainable: "Sustentável", vegetarian: "Vegetariano", seasonal: "Da época", eu: "UE", entity: "Sensor do almoço de hoje", title_opt: "Título", show_week: "Mostrar a semana", show_snack: "Mostrar o lanche", animations: "Animações", illustration_theme: "Ilustração", auto: "Seguir o tema", day: "Dia", night: "Noite", not_found: "Entidade não encontrada: {entity}", no_entity: "Adicione primeiro uma escola com a integração School Canteen" },
  "pl": { title: "Stołówka", lunch_today: "Obiad dzisiaj", no_lunch_today: "Dziś bez obiadu", today: "Dzisiaj", tomorrow: "Jutro", next_week: "Przyszły tydzień", this_week: "Ten tydzień", week_grid: "Siatka tygodnia", no_lunch: "Brak obiadu", off: "Zamknięte", no_menu: "Jadłospis nie jest jeszcze opublikowany", expand: "Pokaż pełną kartę", starter: "Przystawka", main: "Danie główne", side: "Dodatek", dairy: "Nabiał", dessert: "Deser", snack: "Podwieczorek", organic: "Ekologiczne", local: "Lokalne", french_meat: "Mięso francuskie", sustainable: "Zrównoważone", vegetarian: "Wegetariańskie", seasonal: "Sezonowe", eu: "UE", entity: "Czujnik dzisiejszego obiadu", title_opt: "Tytuł", show_week: "Pokaż tydzień", show_snack: "Pokaż podwieczorek", animations: "Animacje", illustration_theme: "Ilustracja", auto: "Zgodnie z motywem", day: "Dzień", night: "Noc", not_found: "Nie znaleziono encji: {entity}", no_entity: "Najpierw dodaj szkołę w integracji School Canteen" },
  "ro": { title: "Cantină", lunch_today: "Prânz azi", no_lunch_today: "Azi nu e cantină", today: "Azi", tomorrow: "Mâine", next_week: "Săptămâna viitoare", this_week: "Săptămâna aceasta", week_grid: "Grila săptămânii", no_lunch: "Fără prânz", off: "Închis", no_menu: "Niciun meniu publicat încă", expand: "Afișează cardul complet", starter: "Antreu", main: "Fel principal", side: "Garnitură", dairy: "Lactate", dessert: "Desert", snack: "Gustare", organic: "Bio", local: "Local", french_meat: "Carne franceză", sustainable: "Durabil", vegetarian: "Vegetarian", seasonal: "De sezon", eu: "UE", entity: "Senzorul prânzului de azi", title_opt: "Titlu", show_week: "Afișează săptămâna", show_snack: "Afișează gustarea", animations: "Animații", illustration_theme: "Ilustrație", auto: "Urmează tema", day: "Zi", night: "Noapte", not_found: "Entitate negăsită: {entity}", no_entity: "Adăugați mai întâi o școală cu integrarea School Canteen" },
  "da": { title: "Kantine", lunch_today: "Frokost i dag", no_lunch_today: "Ingen frokost i dag", today: "I dag", tomorrow: "I morgen", next_week: "Næste uge", this_week: "Denne uge", week_grid: "Ugeoversigt", no_lunch: "Ingen frokost", off: "Lukket", no_menu: "Ingen menu offentliggjort endnu", expand: "Vis hele kortet", starter: "Forret", main: "Hovedret", side: "Tilbehør", dairy: "Mejeriprodukt", dessert: "Dessert", snack: "Snack", organic: "Økologisk", local: "Lokal", french_meat: "Fransk kød", sustainable: "Bæredygtig", vegetarian: "Vegetarisk", seasonal: "Sæson", eu: "EU", entity: "Sensor for dagens frokost", title_opt: "Titel", show_week: "Vis ugen", show_snack: "Vis snacken", animations: "Animationer", illustration_theme: "Illustration", auto: "Følg temaet", day: "Dag", night: "Nat", not_found: "Entitet ikke fundet: {entity}", no_entity: "Tilføj først en skole med integrationen School Canteen" },
  "sv": { title: "Matsal", lunch_today: "Lunch i dag", no_lunch_today: "Ingen lunch i dag", today: "I dag", tomorrow: "I morgon", next_week: "Nästa vecka", this_week: "Den här veckan", week_grid: "Veckoöversikt", no_lunch: "Ingen lunch", off: "Stängt", no_menu: "Ingen matsedel publicerad än", expand: "Visa hela kortet", starter: "Förrätt", main: "Huvudrätt", side: "Tillbehör", dairy: "Mejeriprodukt", dessert: "Efterrätt", snack: "Mellanmål", organic: "Ekologisk", local: "Lokal", french_meat: "Franskt kött", sustainable: "Hållbar", vegetarian: "Vegetarisk", seasonal: "Säsong", eu: "EU", entity: "Sensor för dagens lunch", title_opt: "Titel", show_week: "Visa veckan", show_snack: "Visa mellanmålet", animations: "Animationer", illustration_theme: "Illustration", auto: "Följ temat", day: "Dag", night: "Natt", not_found: "Entiteten hittades inte: {entity}", no_entity: "Lägg först till en skola med integrationen School Canteen" },
  "bg": { title: "Стол", lunch_today: "Обяд днес", no_lunch_today: "Днес няма обяд", today: "Днес", tomorrow: "Утре", next_week: "Следващата седмица", this_week: "Тази седмица", week_grid: "Седмична таблица", no_lunch: "Няма обяд", off: "Затворено", no_menu: "Все още няма публикувано меню", expand: "Показване на пълната карта", starter: "Предястие", main: "Основно ястие", side: "Гарнитура", dairy: "Млечен продукт", dessert: "Десерт", snack: "Закуска", organic: "Био", local: "Местно", french_meat: "Френско месо", sustainable: "Устойчиво", vegetarian: "Вегетарианско", seasonal: "Сезонно", eu: "ЕС", entity: "Сензор за днешния обяд", title_opt: "Заглавие", show_week: "Показване на седмицата", show_snack: "Показване на закуската", animations: "Анимации", illustration_theme: "Илюстрация", auto: "Според темата", day: "Ден", night: "Нощ", not_found: "Обектът не е намерен: {entity}", no_entity: "Първо добавете училище с интеграцията School Canteen" },
  "ru": { title: "Столовая", lunch_today: "Обед сегодня", no_lunch_today: "Сегодня обеда нет", today: "Сегодня", tomorrow: "Завтра", next_week: "Следующая неделя", this_week: "Эта неделя", week_grid: "Таблица недели", no_lunch: "Обеда нет", off: "Закрыто", no_menu: "Меню ещё не опубликовано", expand: "Показать полную карточку", starter: "Закуска", main: "Основное блюдо", side: "Гарнир", dairy: "Молочный продукт", dessert: "Десерт", snack: "Полдник", organic: "Органическое", local: "Местное", french_meat: "Французское мясо", sustainable: "Устойчивое", vegetarian: "Вегетарианское", seasonal: "Сезонное", eu: "ЕС", entity: "Датчик сегодняшнего обеда", title_opt: "Заголовок", show_week: "Показывать неделю", show_snack: "Показывать полдник", animations: "Анимации", illustration_theme: "Иллюстрация", auto: "По теме", day: "День", night: "Ночь", not_found: "Объект не найден: {entity}", no_entity: "Сначала добавьте школу в интеграции School Canteen" },
  "uk": { title: "Їдальня", lunch_today: "Обід сьогодні", no_lunch_today: "Сьогодні обіду немає", today: "Сьогодні", tomorrow: "Завтра", next_week: "Наступний тиждень", this_week: "Цей тиждень", week_grid: "Таблиця тижня", no_lunch: "Обіду немає", off: "Зачинено", no_menu: "Меню ще не опубліковано", expand: "Показати повну картку", starter: "Закуска", main: "Основна страва", side: "Гарнір", dairy: "Молочний продукт", dessert: "Десерт", snack: "Підвечірок", organic: "Органічне", local: "Місцеве", french_meat: "Французьке м'ясо", sustainable: "Стале", vegetarian: "Вегетаріанське", seasonal: "Сезонне", eu: "ЄС", entity: "Датчик сьогоднішнього обіду", title_opt: "Заголовок", show_week: "Показувати тиждень", show_snack: "Показувати підвечірок", animations: "Анімації", illustration_theme: "Ілюстрація", auto: "За темою", day: "День", night: "Ніч", not_found: "Об'єкт не знайдено: {entity}", no_entity: "Спочатку додайте школу в інтеграції School Canteen" },
  "hu": { title: "Menza", lunch_today: "Ebéd ma", no_lunch_today: "Ma nincs ebéd", today: "Ma", tomorrow: "Holnap", next_week: "Jövő hét", this_week: "Ez a hét", week_grid: "Heti táblázat", no_lunch: "Nincs ebéd", off: "Zárva", no_menu: "Még nincs közzétett étlap", expand: "Teljes kártya megjelenítése", starter: "Előétel", main: "Főétel", side: "Köret", dairy: "Tejtermék", dessert: "Desszert", snack: "Uzsonna", organic: "Bio", local: "Helyi", french_meat: "Francia hús", sustainable: "Fenntartható", vegetarian: "Vegetáriánus", seasonal: "Szezonális", eu: "EU", entity: "A mai ebéd érzékelője", title_opt: "Cím", show_week: "A hét megjelenítése", show_snack: "Az uzsonna megjelenítése", animations: "Animációk", illustration_theme: "Illusztráció", auto: "A téma szerint", day: "Nappal", night: "Éjjel", not_found: "Az entitás nem található: {entity}", no_entity: "Előbb adjon hozzá egy iskolát a School Canteen integrációval" },
  "sk": { title: "Jedáleň", lunch_today: "Obed dnes", no_lunch_today: "Dnes bez obeda", today: "Dnes", tomorrow: "Zajtra", next_week: "Budúci týždeň", this_week: "Tento týždeň", week_grid: "Prehľad týždňa", no_lunch: "Bez obeda", off: "Zatvorené", no_menu: "Jedálny lístok ešte nie je zverejnený", expand: "Zobraziť celú kartu", starter: "Predjedlo", main: "Hlavné jedlo", side: "Príloha", dairy: "Mliečny výrobok", dessert: "Dezert", snack: "Olovrant", organic: "Bio", local: "Miestne", french_meat: "Francúzske mäso", sustainable: "Udržateľné", vegetarian: "Vegetariánske", seasonal: "Sezónne", eu: "EÚ", entity: "Snímač dnešného obeda", title_opt: "Názov", show_week: "Zobraziť týždeň", show_snack: "Zobraziť olovrant", animations: "Animácie", illustration_theme: "Ilustrácia", auto: "Podľa témy", day: "Deň", night: "Noc", not_found: "Entita sa nenašla: {entity}", no_entity: "Najprv pridajte školu v integrácii School Canteen" },
  "cs": { title: "Jídelna", lunch_today: "Oběd dnes", no_lunch_today: "Dnes bez oběda", today: "Dnes", tomorrow: "Zítra", next_week: "Příští týden", this_week: "Tento týden", week_grid: "Přehled týdne", no_lunch: "Bez oběda", off: "Zavřeno", no_menu: "Jídelníček zatím není zveřejněn", expand: "Zobrazit celou kartu", starter: "Předkrm", main: "Hlavní jídlo", side: "Příloha", dairy: "Mléčný výrobek", dessert: "Dezert", snack: "Svačina", organic: "Bio", local: "Místní", french_meat: "Francouzské maso", sustainable: "Udržitelné", vegetarian: "Vegetariánské", seasonal: "Sezónní", eu: "EU", entity: "Senzor dnešního oběda", title_opt: "Název", show_week: "Zobrazit týden", show_snack: "Zobrazit svačinu", animations: "Animace", illustration_theme: "Ilustrace", auto: "Podle motivu", day: "Den", night: "Noc", not_found: "Entita nenalezena: {entity}", no_entity: "Nejprve přidejte školu v integraci School Canteen" },
  "sl": { title: "Jedilnica", lunch_today: "Kosilo danes", no_lunch_today: "Danes ni kosila", today: "Danes", tomorrow: "Jutri", next_week: "Naslednji teden", this_week: "Ta teden", week_grid: "Tedenski pregled", no_lunch: "Brez kosila", off: "Zaprto", no_menu: "Jedilnik še ni objavljen", expand: "Prikaži celotno kartico", starter: "Predjed", main: "Glavna jed", side: "Priloga", dairy: "Mlečni izdelek", dessert: "Sladica", snack: "Malica", organic: "Ekološko", local: "Lokalno", french_meat: "Francosko meso", sustainable: "Trajnostno", vegetarian: "Vegetarijansko", seasonal: "Sezonsko", eu: "EU", entity: "Senzor današnjega kosila", title_opt: "Naslov", show_week: "Prikaži teden", show_snack: "Prikaži malico", animations: "Animacije", illustration_theme: "Ilustracija", auto: "Sledi temi", day: "Dan", night: "Noč", not_found: "Entitete ni mogoče najti: {entity}", no_entity: "Najprej dodajte šolo z integracijo School Canteen" },
  "lv": { title: "Ēdnīca", lunch_today: "Pusdienas šodien", no_lunch_today: "Šodien pusdienu nav", today: "Šodien", tomorrow: "Rīt", next_week: "Nākamā nedēļa", this_week: "Šī nedēļa", week_grid: "Nedēļas tabula", no_lunch: "Pusdienu nav", off: "Slēgts", no_menu: "Ēdienkarte vēl nav publicēta", expand: "Rādīt pilno karti", starter: "Uzkoda", main: "Pamatēdiens", side: "Piedeva", dairy: "Piena produkts", dessert: "Deserts", snack: "Launags", organic: "Bioloģisks", local: "Vietējs", french_meat: "Franču gaļa", sustainable: "Ilgtspējīgs", vegetarian: "Veģetārs", seasonal: "Sezonas", eu: "ES", entity: "Šodienas pusdienu sensors", title_opt: "Virsraksts", show_week: "Rādīt nedēļu", show_snack: "Rādīt launagu", animations: "Animācijas", illustration_theme: "Ilustrācija", auto: "Pēc motīva", day: "Diena", night: "Nakts", not_found: "Entītija nav atrasta: {entity}", no_entity: "Vispirms pievienojiet skolu ar integrāciju School Canteen" },
  "el": { title: "Εστιατόριο", lunch_today: "Μεσημεριανό σήμερα", no_lunch_today: "Σήμερα δεν υπάρχει μεσημεριανό", today: "Σήμερα", tomorrow: "Αύριο", next_week: "Την επόμενη εβδομάδα", this_week: "Αυτή την εβδομάδα", week_grid: "Πίνακας εβδομάδας", no_lunch: "Χωρίς μεσημεριανό", off: "Κλειστό", no_menu: "Δεν έχει δημοσιευτεί μενού", expand: "Εμφάνιση πλήρους κάρτας", starter: "Ορεκτικό", main: "Κυρίως πιάτο", side: "Συνοδευτικό", dairy: "Γαλακτοκομικό", dessert: "Επιδόρπιο", snack: "Σνακ", organic: "Βιολογικό", local: "Τοπικό", french_meat: "Γαλλικό κρέας", sustainable: "Βιώσιμο", vegetarian: "Χορτοφαγικό", seasonal: "Εποχικό", eu: "ΕΕ", entity: "Αισθητήρας σημερινού μεσημεριανού", title_opt: "Τίτλος", show_week: "Εμφάνιση εβδομάδας", show_snack: "Εμφάνιση σνακ", animations: "Κινούμενα σχέδια", illustration_theme: "Εικονογράφηση", auto: "Σύμφωνα με το θέμα", day: "Ημέρα", night: "Νύχτα", not_found: "Η οντότητα δεν βρέθηκε: {entity}", no_entity: "Προσθέστε πρώτα ένα σχολείο με την ενσωμάτωση School Canteen" },
  "sr": { title: "Менза", lunch_today: "Ручак данас", no_lunch_today: "Данас нема ручка", today: "Данас", tomorrow: "Сутра", next_week: "Следеће недеље", this_week: "Ове недеље", week_grid: "Преглед недеље", no_lunch: "Нема ручка", off: "Затворено", no_menu: "Јеловник још није објављен", expand: "Прикажи целу картицу", starter: "Предјело", main: "Главно јело", side: "Прилог", dairy: "Млечни производ", dessert: "Десерт", snack: "Ужина", organic: "Органско", local: "Локално", french_meat: "Француско месо", sustainable: "Одрживо", vegetarian: "Вегетаријанско", seasonal: "Сезонско", eu: "ЕУ", entity: "Сензор данашњег ручка", title_opt: "Наслов", show_week: "Прикажи недељу", show_snack: "Прикажи ужину", animations: "Анимације", illustration_theme: "Илустрација", auto: "Прати тему", day: "Дан", night: "Ноћ", not_found: "Ентитет није пронађен: {entity}", no_entity: "Прво додајте школу у интеграцији School Canteen" },
  "sr-Latn": { title: "Menza", lunch_today: "Ručak danas", no_lunch_today: "Danas nema ručka", today: "Danas", tomorrow: "Sutra", next_week: "Sledeće nedelje", this_week: "Ove nedelje", week_grid: "Pregled nedelje", no_lunch: "Nema ručka", off: "Zatvoreno", no_menu: "Jelovnik još nije objavljen", expand: "Prikaži celu karticu", starter: "Predjelo", main: "Glavno jelo", side: "Prilog", dairy: "Mlečni proizvod", dessert: "Desert", snack: "Užina", organic: "Organsko", local: "Lokalno", french_meat: "Francusko meso", sustainable: "Održivo", vegetarian: "Vegetarijansko", seasonal: "Sezonsko", eu: "EU", entity: "Senzor današnjeg ručka", title_opt: "Naslov", show_week: "Prikaži nedelju", show_snack: "Prikaži užinu", animations: "Animacije", illustration_theme: "Ilustracija", auto: "Prati temu", day: "Dan", night: "Noć", not_found: "Entitet nije pronađen: {entity}", no_entity: "Prvo dodajte školu u integraciji School Canteen" },
  "pt-BR": { title: "Cantina", lunch_today: "Almoço hoje", no_lunch_today: "Hoje não há cantina", today: "Hoje", tomorrow: "Amanhã", next_week: "Próxima semana", this_week: "Esta semana", week_grid: "Grelha da semana", no_lunch: "Sem almoço", off: "Fechado", no_menu: "Ainda sem ementa publicada", expand: "Mostrar o cartão completo", starter: "Entrada", main: "Prato principal", side: "Acompanhamento", dairy: "Lacticínio", dessert: "Sobremesa", snack: "Lanche", organic: "Biológico", local: "Local", french_meat: "Carne francesa", sustainable: "Sustentável", vegetarian: "Vegetariano", seasonal: "Da época", eu: "UE", entity: "Sensor do almoço de hoje", title_opt: "Título", show_week: "Mostrar a semana", show_snack: "Mostrar o lanche", animations: "Animações", illustration_theme: "Ilustração", auto: "Seguir o tema", day: "Dia", night: "Noite", not_found: "Entidade não encontrada: {entity}", no_entity: "Adicione primeiro uma escola com a integração School Canteen" },
};

const DOMAIN = 'school_canteen';

const ICONS = {
  canteen: 'M11,9H9V2H7V9H5V2H3V9C3,11.12 4.66,12.84 6.75,12.97V22H9.25V12.97C11.34,12.84 13,11.12 13,9V2H11V9M16,6V14H18.5V22H21V2C18.24,2 16,4.24 16,6Z',
  starter: 'M16.2 11L20.3 4.5L22 5.5L18.6 11H16.2M15.6 12H2V15C2 18.9 5.1 22 9 22H15C18.9 22 22 18.9 22 15V12H15.6Z',
  dairy:
    'M11 17.5C11 16.67 11.67 16 12.5 16C12.79 16 13.06 16.09 13.29 16.23L20.75 11.93C20.35 11.22 19.9 10.55 19.41 9.9C19.29 9.96 19.15 10 19 10C18.45 10 18 9.55 18 9C18 8.8 18.08 8.62 18.18 8.46C16.45 6.64 14.34 5.2 12 4.25C11.85 5.24 11 6 10 6C8.9 6 8 5.11 8 4C8 3.72 8.06 3.45 8.16 3.21C7.3 3.08 6.41 3 5.5 3C5.33 3 5.17 3 5 3.03V9.05C6.14 9.28 7 10.29 7 11.5S6.14 13.72 5 13.95V21L11 17.54C11 17.53 11 17.5 11 17.5M14 9C15.11 9 16 9.9 16 11S15.11 13 14 13 12 12.11 12 11 12.9 9 14 9M9 16C8.45 16 8 15.55 8 15S8.45 14 9 14 10 14.45 10 15 9.55 16 9 16M9 10C8.45 10 8 9.55 8 9S8.45 8 9 8 10 8.45 10 9 9.55 10 9 10Z',
  dessert:
    'M20,10C22,13 17,22 15,22C13,22 13,21 12,21C11,21 11,22 9,22C7,22 2,13 4,10C6,7 9,7 11,8V5C5.38,8.07 4.11,3.78 4.11,3.78C4.11,3.78 6.77,0.19 11,5V3H13V8C15,7 18,7 20,10Z',
  snack:
    'M5 22C3.68 22 3.15 19.64 3.04 18.7A5.56 5.56 0 0 1 3.36 16A2.5 2.5 0 0 1 5.23 14.38C6.4 14.18 7.23 14.88 8.29 15.12A1.21 1.21 0 0 0 9.85 13.75C9.41 12.03 6.28 12 5 12C5 10.14 7.04 9.9 8.5 10.04A10.8 10.8 0 0 1 11.04 10.6C11.54 10.77 12.12 11.2 12.67 11.16C13.5 11.09 13.67 10.23 13.31 9.6C12.44 8.12 9.97 8 8.5 8C8.5 6 10.23 5.62 11.89 5.92A11.58 11.58 0 0 1 14.38 6.71C14.89 6.93 15.5 7.35 16.06 7.16C17.5 6.72 16 5.18 15.36 4.81A6.6 6.6 0 0 0 13.94 4.23C13.4 4.07 12.74 4.13 13.23 3.5A5.13 5.13 0 0 1 15.96 2.26C17.85 1.82 20.46 1.74 20.92 4.12A5.3 5.3 0 0 1 20.07 7.7A38.96 38.96 0 0 1 13.22 16.33A36.6 36.6 0 0 1 8.62 20.32C7.62 21.04 6.3 22 5 22Z',
  expand: 'M10,21V19H6.41L10.91,14.5L9.5,13.09L5,17.59V14H3V21H10M14.5,10.91L19,6.41V10H21V3H14V5H17.59L13.09,9.5L14.5,10.91Z',
  chevron: 'M7.41,8.58L12,13.17L16.59,8.58L18,10L12,16L6,10L7.41,8.58Z',
};

// Label of the integration -> card string and chip tone.
const LABELS = {
  organic: ['organic', 'green'],
  local: ['local', 'blue'],
  french_meat: ['french_meat', 'red'],
  sustainable: ['sustainable', 'teal'],
  vegetarian: ['vegetarian', 'teal'],
  seasonal: ['seasonal', 'amber'],
  eu_dairy: ['eu', 'purple'],
  eu_fruit_vegetable: ['eu', 'purple'],
};
const COURSE_ROWS = ['starter', 'dairy', 'dessert', 'snack'];

function cardLanguage(hass) {
  const language = hass?.locale?.language || hass?.language || 'en';
  if (STRINGS[language]) return language;
  const base = language.split('-')[0];
  return STRINGS[base] ? base : 'en';
}

function tr(hass, key, vars = {}) {
  const text = STRINGS[cardLanguage(hass)][key] ?? STRINGS.en[key] ?? key;
  return text.replace(/\{(\w+)\}/g, (_, name) => vars[name] ?? '');
}

function esc(value) {
  return String(value ?? '').replace(
    /[&<>"']/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c],
  );
}

function svgIcon(path, cls = '') {
  return `<svg class="mdi ${cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="${path}"></path></svg>`;
}

// ── In-place redraw ──
// Home Assistant sets `hass` on every state change of the house. Rewriting the card's whole content then (innerHTML)
// replaces every node: <ha-icon> comes back empty until its own update, the animations start over, the scroll of an
// inner list goes back to the top, a hover or a focus is lost. rcMorph brings the nodes in place in line with the new
// markup instead: same node, text and attributes updated; an item is matched by its key (data-id, data-entity,
// data-key, data-area, data-scene, data-k), the rest by position and tag. What the card's script adds itself after
// drawing is kept: the nodes marked data-rc-own, left where it put them.
const rcIsOwn = (n) => n?.nodeType === 1 && n.hasAttribute("data-rc-own");
const RC_KEYS = ["data-id", "data-entity", "data-key", "data-area", "data-scene", "data-k"];
const rcKeyOf = (n) => {
  if (n.nodeType !== 1) return null;
  for (const k of RC_KEYS) {
    const v = n.getAttribute(k);
    if (v != null) return `${k}=${v}`;
  }
  return null;
};

// A listener of a drawn node. The card binds its nodes again after each drawing: a node kept in place first loses the
// listeners of the drawing before (rcUnbind), or one tap would run them all.
const rcOn = (el, type, listener, options) => {
  if (!el) return;
  (el.rcBound ??= []).push([type, listener, options]);
  el.addEventListener(type, listener, options);
};
const rcUnbind = (el) => {
  for (const bound of el.rcBound || []) el.removeEventListener(...bound);
  el.rcBound = undefined;
};

// A form control shows the value of the new markup, but a text being typed is left alone.
const rcSyncControl = (a, b) => {
  if (a.nodeName === "SELECT") {
    if (a.value !== b.value) a.value = b.value;
  } else if (a.nodeName === "INPUT" || a.nodeName === "TEXTAREA") {
    if (a.type === "checkbox" || a.type === "radio") a.checked = b.checked;
    else if (a.value !== b.value && (a.type === "range" || a.getRootNode().activeElement !== a)) a.value = b.value;
  }
};

const rcPatchNode = (a, b) => {
  if (a.nodeType !== 1) {
    if (a.nodeValue !== b.nodeValue) a.nodeValue = b.nodeValue;
    return;
  }
  rcUnbind(a);
  for (const { name, value } of b.attributes) if (a.getAttribute(name) !== value) a.setAttribute(name, value);
  for (const { name } of [...a.attributes]) if (!b.hasAttribute(name)) a.removeAttribute(name);
  // A custom element drawn empty fills itself: what it holds is its own.
  if (b.childNodes.length || !a.localName.includes("-")) rcMorphChildren(a, b);
  rcSyncControl(a, b);
};

// A key only counts when it is unique among the siblings (three buttons of one device share its data-entity): the
// others are matched by position and tag.
const rcUniqueKeys = (nodes) => {
  const seen = new Map();
  const name = (n) => {
    const k = rcKeyOf(n);
    return k == null ? null : `${n.nodeName}|${k}`;
  };
  for (const n of nodes) seen.set(name(n), (seen.get(name(n)) ?? 0) + 1);
  return (n) => (seen.get(name(n)) === 1 ? name(n) : null);
};

const rcMorphChildren = (from, to) => {
  const old = [...from.childNodes].filter((n) => !rcIsOwn(n));
  const fresh = [...to.childNodes];
  const oldKey = rcUniqueKeys(old);
  const newKey = rcUniqueKeys(fresh);
  const keyed = new Map(old.map((n) => [oldKey(n), n]));
  const used = new Set();
  let cursor = 0;
  let prev = null;
  for (const n of fresh) {
    const k = newKey(n);
    let match = k == null ? null : keyed.get(k);
    if (k == null) {
      while (cursor < old.length && (used.has(old[cursor]) || oldKey(old[cursor]) != null)) cursor++;
      if (old[cursor]?.nodeName === n.nodeName) match = old[cursor++];
    }
    if (match) {
      used.add(match);
      rcPatchNode(match, n);
    } else match = n;
    // Where it goes: right after the previous node, the card's own nodes staying where they are.
    let ref = prev ? prev.nextSibling : from.firstChild;
    while (rcIsOwn(ref)) ref = ref.nextSibling;
    if (ref !== match) from.insertBefore(match, ref);
    prev = match;
  }
  for (const n of old) if (!used.has(n) && n.parentNode === from) n.remove();
};

// `el`'s content brought in line with `html`, in place (see above); a plain rewrite where there is no DOM to morph.
const rcMorph = (el, html) => {
  const next = document.createElement("template");
  if (!el.childNodes || !next.content) {
    el.innerHTML = html;
    return;
  }
  next.innerHTML = html;
  rcMorphChildren(el, next.content);
};

/** Today's lunch sensors of the integration (the ones the card can show). */
function todaySensors(hass) {
  return Object.values(hass?.entities || {})
    .filter((e) => e.platform === DOMAIN && e.translation_key === 'today')
    .map((e) => e.entity_id)
    .sort();
}

/** The next-lunch sensor on the same device as the today sensor. */
function nextSensor(hass, todayId) {
  const deviceId = hass?.entities?.[todayId]?.device_id;
  if (!deviceId) return undefined;
  return Object.values(hass.entities).find(
    (e) => e.platform === DOMAIN && e.translation_key === 'next' && e.device_id === deviceId,
  )?.entity_id;
}

function schoolName(hass, todayId) {
  const deviceId = hass?.entities?.[todayId]?.device_id;
  const device = deviceId && hass?.devices?.[deviceId];
  return device ? device.name_by_user || device.name || '' : '';
}

function dayName(hass, iso, style = 'short') {
  if (!iso) return '';
  try {
    return new Intl.DateTimeFormat(hass?.locale?.language || 'en', { weekday: style, timeZone: 'UTC' }).format(
      new Date(`${iso}T00:00:00Z`),
    );
  } catch (_err) {
    return iso;
  }
}

/** Days from one ISO date to another. */
function daysBetween(from, to) {
  return Math.round((Date.parse(`${to}T00:00:00Z`) - Date.parse(`${from}T00:00:00Z`)) / 86400000);
}

/** The name of a coming day: its weekday, with the date when it is a week away or more (after a holiday). */
function comingDay(hass, today, iso) {
  if (!iso || daysBetween(today, iso) < 7) return dayName(hass, iso, 'long');
  return new Intl.DateTimeFormat(hass?.locale?.language || 'en', {
    weekday: 'short',
    day: 'numeric',
    month: 'short',
    timeZone: 'UTC',
  }).format(new Date(`${iso}T00:00:00Z`));
}

function isNight(hass, config) {
  if (config.illustration_theme === 'night') return true;
  if (config.illustration_theme === 'day') return false;
  return Boolean(hass?.themes?.darkMode);
}

/** Everything the card shows, read from the today sensor and the next-lunch sensor. */
function canteenModel(hass, config) {
  const todayId = config.entity || todaySensors(hass)[0];
  if (!todayId) return { error: tr(hass, 'no_entity') };
  const today = hass?.states?.[todayId];
  if (!today) return { error: tr(hass, 'not_found', { entity: todayId }) };
  const nextId = config.next_entity || nextSensor(hass, todayId);
  const next = nextId ? hass.states[nextId] : undefined;
  const lunch = today.attributes || {};
  const todayDate = lunch.date || new Date().toISOString().slice(0, 10);
  const upcoming = Array.isArray(next?.attributes?.upcoming) ? next.attributes.upcoming : [];
  const weekday = new Date(`${todayDate}T00:00:00Z`).getUTCDay();
  return {
    todayId,
    school: schoolName(hass, todayId),
    today: { ...lunch, date: todayDate },
    next: next?.attributes?.date ? next.attributes : null,
    // Saturday and Sunday: the two columns show the next two lunches (Monday and Tuesday) instead.
    weekend: weekday === 0 || weekday === 6,
    upcoming,
    week: Array.isArray(lunch.week) ? lunch.week : [],
    served: Boolean(lunch.served && today.state && today.state !== 'unknown' && today.state !== 'unavailable'),
    available: today.state !== 'unavailable',
  };
}

function chipsHtml(hass, labels) {
  const seen = new Set();
  return (labels || [])
    .map((label) => {
      const [key, tone] = LABELS[label] || [null, 'gray'];
      const text = key ? tr(hass, key) : label;
      if (seen.has(text)) return '';
      seen.add(text);
      return `<span class="chip ${tone}">${esc(text)}</span>`;
    })
    .join('');
}

function plateHtml(kind) {
  const main = kind === 'today' ? '#D85A30' : '#378ADD';
  return `<div class="plate"><i style="width:13px;height:13px;background:${main};left:6px;top:8px"></i><i style="width:10px;height:10px;background:#FAC775;left:16px;top:15px"></i></div>`;
}

/** The two columns: today and the next lunch, or on weekends the next two lunches. */
function columns(model) {
  if (model.weekend) {
    const first = model.upcoming[0] || model.next;
    return [
      [first, 'today', true],
      [model.upcoming[1] || null, 'tomorrow', true],
    ];
  }
  // The next lunch is not always tomorrow (Friday, eve of a public holiday, holidays): then it goes by its own day.
  const next = model.next || model.week.find((day) => daysBetween(model.today.date, day.date) === 1) || null;
  return [
    [model.today, 'today', false],
    [next, 'tomorrow', Boolean(next) && daysBetween(model.today.date, next.date) !== 1],
  ];
}

function dayColumn(hass, config, today, meal, kind, byDay = false) {
  const eye = byDay ? comingDay(hass, today, meal?.date) : `${tr(hass, kind)} · ${dayName(hass, meal?.date)}`;
  if (!meal?.served || !meal.main) {
    const reason = meal?.closed_reason || (meal ? tr(hass, 'no_lunch') : tr(hass, 'no_menu'));
    return `<div class="day ${kind} closed"><div class="eye">${esc(meal ? eye : byDay ? '' : tr(hass, kind))}</div><div class="main">${esc(reason)}</div><div class="side">${esc(tr(hass, 'no_lunch'))}</div></div>`;
  }
  const rows = COURSE_ROWS.filter((course) => course !== 'snack' || config.show_snack !== false)
    .filter((course) => meal[course])
    .map(
      (course) =>
        `<div class="course" title="${esc(tr(hass, course))}">${svgIcon(ICONS[course])}<span>${esc(meal[course])}</span></div>`,
    )
    .join('');
  return `<div class="day ${kind}">
    <div class="eye">${esc(eye)}</div>
    <div class="top">${plateHtml(kind)}<div><div class="main">${esc(meal.main)}</div>${meal.side ? `<div class="side">${esc(meal.side)}</div>` : ''}</div></div>
    ${rows}
    <div class="chips">${chipsHtml(hass, meal.labels)}</div>
  </div>`;
}

function weekHtml(hass, model, open) {
  if (!model.week.length) return '';
  const [[left], [right]] = columns(model);
  const cls = (day) =>
    [
      'd',
      day.date === left?.date ? 'is-today' : '',
      day.date === right?.date ? 'is-next' : '',
      day.served ? '' : 'off',
    ]
      .filter(Boolean)
      .join(' ');
  const strip = model.week
    .map(
      (day) =>
        `<div class="${cls(day)}"><b>${esc(dayName(hass, day.date))}</b><span class="ell">${esc(day.served ? day.main : day.closed_reason || tr(hass, 'off'))}</span></div>`,
    )
    .join('');
  const grid = model.week
    .map(
      (day) =>
        `<div class="${cls(day)}"><b>${esc(dayName(hass, day.date))}</b>${
          day.served
            ? `${esc(day.starter || '')}<b class="m">${esc(day.main)}</b>${chipsHtml(hass, (day.labels || []).filter((l) => l === 'vegetarian'))}${esc(day.dairy || '')}<br>${esc(day.dessert || '')}`
            : esc(day.closed_reason || tr(hass, 'off'))
        }</div>`,
    )
    .join('');
  return `<div class="tile week">
    <div class="wh"><span>${esc(tr(hass, model.week[0].date > model.today.date ? 'next_week' : 'this_week'))}</span><button class="grid-toggle" aria-expanded="${open}">${esc(tr(hass, 'week_grid'))}${svgIcon(ICONS.chevron, open ? 'up' : '')}</button></div>
    <div class="wk${open ? ' grid' : ''}">${open ? grid : strip}</div>
  </div>`;
}

// The self-service counter, 230 × 80 (x 200 to 430), at the right of the header and fading in after the text: with a lunch,
// the dishes behind the glass and the pot steaming; without, the shutter down and the menu board saying so.
function sceneHtml(served, night, closed) {
  const k = (day, dark) => (night ? dark : day);
  const board = `<rect x="230" y="10" width="46" height="32" rx="2" fill="${k("#a87447", "#6b4d35")}"/><rect x="232.5" y="12.5" width="41" height="27" fill="#2f4a3f"/><text x="253" y="20.5" text-anchor="middle" font-size="6" font-weight="700" fill="#fff">MENU</text>`;
  const counter = `<rect x="286" y="58" width="144" height="22" fill="${k("#b9c4ce", "#5f6b7a")}"/><rect x="284" y="55" width="148" height="4" rx="1" fill="${k("#dfe5ea", "#8b97a5")}"/><path d="M286 59h144v3h-144Z" fill="#000" opacity=".1"/><path d="M286 64h144M322 61v19M358 61v19M394 61v19" stroke="#fff" stroke-width=".8" opacity=".35"/>`;
  const pot = `<path d="M388 39h30v13q0 4 -4 4h-22q-4 0 -4 -4Z" fill="${k("#8996a4", "#6b7786")}"/><path d="M388 39h9v17h-5q-4 0 -4 -4Z" fill="#fff" opacity=".2"/><rect x="385.5" y="36.5" width="35" height="4" rx="1.5" fill="${k("#a9b5c1", "#8b97a5")}"/><path d="M384 45h4M418 45h4" stroke="#5a6674" stroke-width="2.6" stroke-linecap="round"/>`;
  const text = esc(closed.toUpperCase());
  const size = Math.min(7.5, 62 / Math.max(1, closed.length)).toFixed(1);
  return `<svg class="scene" viewBox="200 0 230 80" preserveAspectRatio="xMaxYMax slice" aria-hidden="true">${board}${counter}${
    served
      ? `<path d="M238 26h20M238 30.5h26M238 35h16" stroke="#e9f5ee" stroke-width="1.2" stroke-linecap="round" opacity=".8"/><path d="M264 24.5l1.5 1.5l3 -3" stroke="#ffd166" stroke-width="1.3" fill="none"/><path d="M290 50h27l-2 6h-23Z" fill="${k("#eef2f5", "#a4afbb")}" stroke="${k("#aab6c1", "#7c8896")}" stroke-width=".7"/><g fill="#ff8a3c"><circle cx="296" cy="49" r="4"/><circle cx="303.5" cy="47.5" r="4.6"/><circle cx="311" cy="49" r="4"/></g><g fill="#ffb46b"><circle cx="295" cy="47.5" r="1.4"/><circle cx="302" cy="45.5" r="1.7"/><circle cx="310" cy="47.5" r="1.4"/></g><path d="M320 50h27l-2 6h-23Z" fill="${k("#eef2f5", "#a4afbb")}" stroke="${k("#aab6c1", "#7c8896")}" stroke-width=".7"/><g fill="#59b548"><circle cx="326" cy="49" r="4"/><circle cx="333.5" cy="47.5" r="4.6"/><circle cx="341" cy="49" r="4"/></g><g fill="#8fd672"><circle cx="325" cy="47.5" r="1.4"/><circle cx="332" cy="45.5" r="1.7"/><circle cx="340" cy="47.5" r="1.4"/></g><path d="M350 50h27l-2 6h-23Z" fill="${k("#eef2f5", "#a4afbb")}" stroke="${k("#aab6c1", "#7c8896")}" stroke-width=".7"/><g fill="#ffd35a"><circle cx="356" cy="49" r="4"/><circle cx="363.5" cy="47.5" r="4.6"/><circle cx="371" cy="49" r="4"/></g><g fill="#fff0a8"><circle cx="355" cy="47.5" r="1.4"/><circle cx="362" cy="45.5" r="1.7"/><circle cx="370" cy="47.5" r="1.4"/></g><path d="M288 55V32M379 55V32" stroke="${k("#9fabb7", "#8b97a5")}" stroke-width="1.8"/><path d="M286 32H381L376 42H291Z" fill="#dff3ff" opacity="${k("0.6", "0.25")}"/><path d="M286 32H381" stroke="${k("#fff", "#a4afbb")}" stroke-width="2.2"/>${pot}<path d="M412 38L421 21" stroke="#c2ccd5" stroke-width="2" stroke-linecap="round"/><g fill="none" stroke="${k('#a9b5c1', '#b9c3d2')}" stroke-width="1.7" stroke-linecap="round"><path class="steam s1" d="M394 33q-3 -4 0 -7t0 -7"/><path class="steam s2" d="M401 33q-3 -4 0 -7t0 -7"/><path class="steam s3" d="M408 33q-3 -4 0 -7t0 -7"/></g>`
      : `<text x="253" y="33.5" text-anchor="middle" font-size="${size}" font-weight="700" fill="#ffd166">${text}</text><rect x="284" y="2" width="98" height="54" fill="${k("#ccd5dc", "#6a7789")}" rx="1"/><path d="M284 6h98M284 10.2h98M284 14.4h98M284 18.6h98M284 22.8h98M284 27h98M284 31.2h98M284 35.4h98M284 39.6h98M284 43.8h98M284 48h98M284 52.2h98" stroke="${k("#a9b4c0", "#46525f")}" stroke-width="1" fill="none" stroke-linecap="round" stroke-linejoin="round"/><rect x="284" y="53" width="98" height="3" fill="#59636f" rx="1"/>${pot}`
  }</svg>`;
}


// The picture fades in right of the header's text, whatever its length and the card's width: --sf0 and --sf1 are where
// the fade starts and ends in the picture. `limit`: the share of the picture the text may cover at most.
const fitScene = (root, text, limit) => {
  const banner = root?.querySelector?.(".hd");
  const box = banner?.querySelector?.(".scene")?.getBoundingClientRect?.();
  if (!box?.width || !banner.style?.setProperty) return;
  let end = 0;
  for (const n of banner.querySelectorAll(text)) {
    const range = document.createRange();
    range.selectNodeContents(n);
    end = Math.max(end, Math.min(n.getBoundingClientRect().right, range.getBoundingClientRect().right));
  }
  const from = Math.round(Math.min(Math.max(end - box.left - 4, 0), box.width * limit));
  banner.style.setProperty("--sf0", `${from}px`);
  banner.style.setProperty("--sf1", `${from + Math.round(box.width * 0.15)}px`);
};

function headerHtml(hass, config, model, mini, expanded) {
  const served = model.served;
  const pill = `<span class="pill ${served ? 'on' : 'off'}">${esc(tr(hass, served ? 'lunch_today' : 'no_lunch_today'))}</span>`;
  let sub = `<div class="sub">${esc(model.school)}</div>`;
  if (mini && !expanded) {
    const [[first], [second]] = columns(model);
    const firstText = model.weekend
      ? `${comingDay(hass, model.today.date, first?.date)}: ${first?.main || tr(hass, 'no_menu')}`
      : `${tr(hass, 'today')}: ${served ? model.today.main : model.today.closed_reason || tr(hass, 'no_lunch')}`;
    const secondText = second?.main ? `${comingDay(hass, model.today.date, second.date)}: ${second.main}` : '';
    sub = `<div class="slugs"><span class="slug today">${esc(firstText)}</span>${
      secondText ? `<span class="slug next">${esc(secondText)}</span>` : ''
    }</div>`;
  }
  const button = mini
    ? `<button class="expand" aria-label="${esc(tr(hass, 'expand'))}" aria-expanded="${expanded}">${svgIcon(ICONS.expand)}</button>`
    : '';
  return `<div class="hd">${button}
    <div class="ic ${served ? 'on' : ''}">${svgIcon(ICONS.canteen)}</div>
    <div class="hd-text"><div class="ttl"><span>${esc(config.title || tr(hass, 'title'))}</span>${pill}</div>${sub}</div>
    ${sceneHtml(served, isNight(hass, config), tr(hass, 'off'))}
    <div class="floor"></div>
  </div>`;
}

const STYLES = `
:host { display: block; }
ha-card { display: block; overflow: hidden; container-type: inline-size; container-name: canteen;
  background: var(--ha-card-background, var(--card-background-color, #fff)); color: var(--primary-text-color, #2c2c2c);
  border-radius: var(--ha-card-border-radius, 12px); border: var(--ha-card-border-width, 1px) solid var(--ha-card-border-color, var(--divider-color, #e0e0e0));
  font-family: var(--paper-font-body1_-_font-family, Roboto, sans-serif); }
button { font: inherit; background: none; border: none; cursor: pointer; color: inherit; padding: 0; }
.mdi { width: 14px; height: 14px; fill: currentColor; flex: none; }
.hd { position: relative; height: 90px; display: flex; align-items: center; gap: 12px; padding: 0 14px 10px; box-sizing: border-box; overflow: hidden;
  background: repeating-linear-gradient(rgba(190,120,60,.1) 0 1px, transparent 1px 8px), conic-gradient(at 1px 8px, transparent 75%, rgba(190,120,60,.1) 0) 0 0 / 20px 16px, conic-gradient(at 1px 8px, transparent 75%, rgba(190,120,60,.1) 0) 10px 8px / 20px 16px, linear-gradient(#fff4e2, #fbe3c4); }
.night .hd { background: repeating-linear-gradient(rgba(0,0,0,.16) 0 1px, transparent 1px 8px), conic-gradient(at 1px 8px, transparent 75%, rgba(0,0,0,.16) 0) 0 0 / 20px 16px, conic-gradient(at 1px 8px, transparent 75%, rgba(0,0,0,.16) 0) 10px 8px / 20px 16px, linear-gradient(#3b2f2a, #483a32); }
.ic { width: 40px; height: 40px; border-radius: 50%; display: flex; align-items: center; justify-content: center; flex: none; z-index: 1;
  background: var(--card-background-color, #fff); border: 1px solid #d1d1d1; color: #878787; }
.ic.on { border-color: #f0997b; color: #d85a30; }
.ic .mdi { width: 22px; height: 22px; }
.hd-text { min-width: 0; z-index: 1; position: relative; }
.ttl { display: flex; align-items: center; gap: 8px; font-size: 17px; font-weight: 500; }
.pill { font-size: 11px; font-weight: 400; border-radius: 10px; padding: 2px 8px; display: inline-flex; align-items: center; gap: 4px; white-space: nowrap; }
.pill::before { content: ""; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
.pill.on { background: #eaf3de; color: #27500a; }
.pill.off { background: #efefef; color: #444; }
.night .pill.on { background: #27500a; color: #eaf3de; }
.night .pill.off { background: #3a3a3a; color: #d1d1d1; }
.sub { font-size: 12px; color: var(--secondary-text-color, #5e5e5e); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.slugs { display: flex; flex-direction: column; align-items: flex-start; gap: 3px; margin-top: 3px; }
.slug { font-size: 12px; border-radius: 8px; padding: 2px 8px; max-width: 200px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.slug.today { background: #faece7; color: #993c1d; }
.slug.next { background: #e6f1fb; color: #185fa5; }
.night .slug.today { background: #3a2219; color: #f0997b; }
.night .slug.next { background: #14273a; color: #85b7eb; }
/* The picture fades in after the text; --k is its scale. */
.scene { position: absolute; right: 0; bottom: 10px; width: calc(230px * var(--k, 1)); height: calc(80px * var(--k, 1)); overflow: hidden;
  -webkit-mask-image: linear-gradient(90deg, transparent var(--sf0, 0px), #000 var(--sf1, 34px), #000 calc(100% - var(--sf2, 0px)), transparent); mask-image: linear-gradient(90deg, transparent var(--sf0, 0px), #000 var(--sf1, 34px), #000 calc(100% - var(--sf2, 0px)), transparent); }
.mini .scene { right: 30px; --sf2: 14px; }
@container canteen (max-width: 340px) { .scene { --k: 0.75; } }
.steam { animation: steam 2.4s ease-in-out infinite; }
.steam.s2 { animation-delay: -0.8s; } .steam.s3 { animation-delay: -1.6s; }
@keyframes steam { 0% { transform: translateY(0); opacity: 0.8; } 100% { transform: translateY(-8px); opacity: 0; } }
@media (prefers-reduced-motion: reduce) { .steam { animation: none; } }
.floor { position: absolute; left: 0; right: 0; bottom: 0; height: 10px; background: linear-gradient(#a3afb9, #a3afb9) 0 0 / 100% 1px no-repeat, repeating-linear-gradient(90deg, #aeb9c2 0 1px, #cbd3da 1px 20px); }
.night .floor { background: linear-gradient(#5a6574, #5a6574) 0 0 / 100% 1px no-repeat, repeating-linear-gradient(90deg, #333d4a 0 1px, #434e5c 1px 20px); }
.expand { position: absolute; right: 10px; top: 10px; width: 28px; height: 28px; border-radius: 50%; z-index: 2; display: flex;
  align-items: center; justify-content: center; background: rgba(255, 255, 255, 0.8); color: #5e5e5e; }
.night .expand { background: rgba(0, 0, 0, 0.4); color: #d1d1d1; }
.two { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 8px; margin: 10px; }
@container canteen (max-width: 330px) { .two { grid-template-columns: minmax(0, 1fr); } }
.day { border-radius: 10px; padding: 10px; border: 1px solid transparent; min-width: 0; }
.day.today { background: #faece7; border-color: #f0997b; }
.day.tomorrow { background: #e6f1fb; border-color: #85b7eb; }
.night .day.today { background: #3a2219; border-color: #993c1d; }
.night .day.tomorrow { background: #14273a; border-color: #185fa5; }
.day.closed { background: var(--secondary-background-color, #f3f3f3); border: 1px dashed var(--divider-color, #d1d1d1); }
.day.closed .main { margin-top: 12px; color: var(--secondary-text-color, #5e5e5e); }
.eye { font-size: 10px; letter-spacing: 0.05em; font-weight: 500; text-transform: uppercase; }
.today .eye { color: #993c1d; } .tomorrow .eye { color: #185fa5; }
.night .today .eye { color: #f0997b; } .night .tomorrow .eye { color: #85b7eb; }
.closed .eye { color: var(--secondary-text-color, #5e5e5e); }
.top { display: flex; gap: 8px; align-items: center; margin: 4px 0 6px; }
.plate { width: 32px; height: 32px; border-radius: 50%; background: var(--card-background-color, #fff); border: 3px solid #f0997b; flex: none; position: relative; }
.tomorrow .plate { border-color: #85b7eb; }
.plate i { position: absolute; border-radius: 50%; }
.main { font-size: 14px; font-weight: 500; line-height: 1.25; overflow-wrap: anywhere; }
.side { font-size: 11px; color: var(--secondary-text-color, #5e5e5e); }
.course { display: flex; gap: 6px; align-items: baseline; font-size: 12px; line-height: 1.3; padding: 3px 0;
  border-top: 0.5px solid var(--divider-color, rgba(0, 0, 0, 0.1)); overflow-wrap: anywhere; }
.course .mdi { width: 13px; height: 13px; color: var(--secondary-text-color, #5e5e5e); position: relative; top: 2px; }
.chips { display: flex; flex-wrap: wrap; gap: 3px; margin-top: 4px; }
.chip { font-size: 10px; border-radius: 8px; padding: 1px 6px; white-space: nowrap; }
.chip.green { background: #eaf3de; color: #27500a; } .chip.blue { background: #e6f1fb; color: #0c447c; }
.chip.teal { background: #e1f5ee; color: #085041; } .chip.amber { background: #faeeda; color: #633806; }
.chip.purple { background: #eeedfe; color: #3c3489; } .chip.red { background: #fcebeb; color: #791f1f; }
.chip.gray { background: #efefef; color: #444; }
.night .chip.green { background: #27500a; color: #eaf3de; } .night .chip.blue { background: #0c447c; color: #e6f1fb; }
.night .chip.teal { background: #085041; color: #e1f5ee; } .night .chip.amber { background: #633806; color: #faeeda; }
.night .chip.purple { background: #3c3489; color: #eeedfe; } .night .chip.red { background: #791f1f; color: #fcebeb; }
.night .chip.gray { background: #444; color: #efefef; }
.tile { background: var(--secondary-background-color, #f3f3f3); border-radius: 10px; padding: 10px; margin: 10px; }
.wh { display: flex; justify-content: space-between; align-items: center; font-size: 13px; color: var(--secondary-text-color, #5e5e5e); margin-bottom: 6px; }
.grid-toggle { display: inline-flex; align-items: center; gap: 2px; font-size: 13px; color: #993c1d; }
.night .grid-toggle { color: #f0997b; }
.grid-toggle .mdi { width: 16px; height: 16px; transition: transform 0.2s; }
.grid-toggle .mdi.up { transform: rotate(180deg); }
.wk { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 5px; }
.d { background: var(--card-background-color, #fff); border-radius: 9px; padding: 6px 3px; text-align: center; font-size: 11px;
  color: var(--secondary-text-color, #5e5e5e); line-height: 1.35; border: 1px solid transparent; min-width: 0; }
.d b { display: block; color: var(--primary-text-color, #2c2c2c); font-weight: 500; }
.d .ell { display: block; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.d.is-today { background: #faece7; border-color: #f0997b; } .d.is-next { background: #e6f1fb; border-color: #85b7eb; }
.night .d.is-today { background: #3a2219; border-color: #993c1d; } .night .d.is-next { background: #14273a; border-color: #185fa5; }
.d.off { background: transparent; border: 1px dashed var(--divider-color, #d1d1d1); }
.wk.grid .d { text-align: left; padding: 6px 5px; overflow-wrap: anywhere; }
.wk.grid .d b.m { margin: 2px 0; }
.wk.grid .chip { display: inline-block; margin-bottom: 2px; }
.error { padding: 16px; color: var(--error-color, #db4437); }
`;

// `animations: false` stops everything that moves in one card: what the system's reduced motion setting does, for that card
// alone. Its style sheet stays on the card's shadow root whatever the card draws in it.
const PL_STILL = `
  :host, *, *::before, *::after { animation: none !important; transition: none !important; }
`;
let plStillSheet = null;
const plStill = (card) => {
  const root = card.shadowRoot;
  if (!root?.adoptedStyleSheets || !!card._plStill === root.adoptedStyleSheets.includes(plStillSheet)) return;
  if (!plStillSheet) {
    plStillSheet = new CSSStyleSheet();
    plStillSheet.replaceSync(PL_STILL);
  }
  const others = root.adoptedStyleSheets.filter((sheet) => sheet !== plStillSheet);
  root.adoptedStyleSheets = card._plStill ? [...others, plStillSheet] : others;
};

class SchoolCanteenBaseCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    this._grid = false;
    this._expanded = false;
    this._onOutside = (event) => {
      if (!event.composedPath?.().includes(this) && (this._grid || this._expanded)) {
        this._grid = false;
        this._expanded = false;
        this._render();
      }
    };
  }

  setConfig(config) {
    if (!config || typeof config !== 'object') throw new Error('Invalid configuration');
    this._config = { show_week: true, show_snack: true, illustration_theme: 'auto', ...config };
    this._plStill = config.animations === false;
    plStill(this);
    this._render();
  }

  set hass(hass) {
    const before = this._hass;
    this._hass = hass;
    const watched = (h) => {
      const model = canteenModel(h, this._config || {});
      return [model.todayId && h?.states?.[model.todayId], model.todayId && h?.states?.[nextSensor(h, model.todayId)]];
    };
    if (before && this._config) {
      const [a, b] = watched(before);
      const [c, d] = watched(hass);
      if (a === c && b === d && before.themes?.darkMode === hass.themes?.darkMode && before.locale === hass.locale) return;
    }
    this._render();
  }

  connectedCallback() {
    document.addEventListener('click', this._onOutside, true);
    // The picture fades in after the text: measured again at each new width.
    if (typeof ResizeObserver !== 'function') return;
    this._resize ??= new ResizeObserver(() => requestAnimationFrame(() => this._fit()));
    this._resize.observe(this);
  }

  disconnectedCallback() {
    document.removeEventListener('click', this._onOutside, true);
    this._resize?.disconnect();
    // Leaving the page: open sections come back closed.
    this._grid = false;
    this._expanded = false;
  }

  getCardSize() {
    return this.constructor.mini && !this._expanded ? 2 : 6;
  }

  getGridOptions() {
    return this.constructor.mini && !this._expanded
      ? { columns: 12, rows: 2, min_columns: 6, min_rows: 2 }
      : { columns: 12, min_columns: 6 };
  }

  static getConfigElement() {
    return document.createElement('school-canteen-card-editor');
  }

  static getStubConfig(hass) {
    const entity = todaySensors(hass)[0];
    return entity ? { entity } : {};
  }

  _fit() {
    fitScene(this.shadowRoot, '.hd-text :is(.ttl > span, .sub, .slug)', 0.55);
  }

  // Writes the card in place (see rcMorph): the nodes stay, so the page keeps its scroll position, the card its
  // animations and its focus.
  _fill(html) {
    rcMorph(this.shadowRoot, html);
  }

  _render() {
    if (!this._config || !this._hass || !this.shadowRoot) return;
    const hass = this._hass;
    const config = this._config;
    const mini = this.constructor.mini;
    const model = canteenModel(hass, config);
    const night = isNight(hass, config);
    let body;
    if (model.error) {
      body = `<div class="error">${esc(model.error)}</div>`;
    } else {
      const header = headerHtml(hass, config, model, mini, this._expanded);
      const full =
        !mini || this._expanded
          ? `<div class="two">${columns(model)
              .map(([meal, kind, byDay]) => dayColumn(hass, config, model.today.date, meal, kind, byDay))
              .join('')}</div>${
              config.show_week !== false ? weekHtml(hass, model, this._grid) : ''
            }`
          : '';
      body = header + full;
    }
    this._fill(`<style>${STYLES}</style><ha-card class="${night ? 'night' : ''}${mini ? ' mini' : ''}">${body}</ha-card>`);
    this._fit();
    rcOn(this.shadowRoot.querySelector('.grid-toggle'), 'click', (event) => {
      event.stopPropagation();
      this._grid = !this._grid;
      this._render();
    });
    rcOn(this.shadowRoot.querySelector('.expand'), 'click', (event) => {
      event.stopPropagation();
      this._expanded = !this._expanded;
      if (!this._expanded) this._grid = false;
      this._render();
    });
  }
}

class SchoolCanteenCard extends SchoolCanteenBaseCard {
  static mini = false;
}

class SchoolCanteenMiniCard extends SchoolCanteenBaseCard {
  static mini = true;

  static getConfigElement() {
    return document.createElement('school-canteen-card-editor');
  }
}

/** Visual editor: the mini-card's editor also offers the options of the full card its expanded view uses. */
class SchoolCanteenCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { ...config };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  _schema() {
    const hass = this._hass;
    return [
      { name: 'entity', selector: { entity: { integration: DOMAIN, domain: 'sensor', include_entities: todaySensors(hass) } } },
      { name: 'title', selector: { text: {} } },
      {
        type: 'grid',
        name: '',
        schema: [
          { name: 'show_week', selector: { boolean: {} } },
          { name: 'show_snack', selector: { boolean: {} } },
          { name: 'animations', selector: { boolean: {} } },
        ],
      },
      {
        name: 'illustration_theme',
        selector: {
          select: {
            mode: 'dropdown',
            options: [
              { value: 'auto', label: tr(hass, 'auto') },
              { value: 'day', label: tr(hass, 'day') },
              { value: 'night', label: tr(hass, 'night') },
            ],
          },
        },
      },
    ];
  }

  _render() {
    if (!this._hass || !this._config) return;
    if (!this._form) {
      this._form = document.createElement('ha-form');
      this._form.computeLabel = (field) =>
        tr(this._hass, { entity: 'entity', title: 'title_opt' }[field.name] || field.name);
      this._form.addEventListener('value-changed', (event) => {
        this._config = { ...this._config, ...event.detail.value };
        if (this._config.animations === true) delete this._config.animations;
        this.dispatchEvent(new CustomEvent('config-changed', { detail: { config: this._config }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.schema = this._schema();
    this._form.data = { show_week: true, show_snack: true, animations: true, illustration_theme: 'auto', ...this._config };
  }
}

const define = (name, element) => {
  if (!customElements.get(name)) customElements.define(name, element);
};
define('school-canteen-card', SchoolCanteenCard);
define('school-canteen-mini-card', SchoolCanteenMiniCard);
define('school-canteen-card-editor', SchoolCanteenCardEditor);

window.customCards = window.customCards || [];
for (const [type, name, description] of [
  ['school-canteen-card', 'School Canteen', "Today's and tomorrow's school lunch side by side, and the week."],
  ['school-canteen-mini-card', 'School Canteen (mini)', "Today's and tomorrow's main course; expands to the full card."],
]) {
  if (!window.customCards.some((card) => card.type === type)) {
    window.customCards.push({ type, name, description, preview: true, documentationURL: 'https://github.com/juju35/ha-school-canteen' });
  }
}

console.info(`%c SCHOOL-CANTEEN-CARD %c ${SCHOOL_CANTEEN_CARD_VERSION} `, 'background:#D85A30;color:#fff', 'background:#444;color:#fff');
