"""Localised Rodinka Pro and release-gated photo sharing copy."""
PRO_PLANNING_COPY = {
    "cs": (
        (
            "Chytré přidávání: z diktátu nebo textu návrhy úkolů a nákupu",
            "Chytré přidávání s AI",
            "Napište nebo na podporovaném zařízení nadiktujte třeba „koupit mléko a zítra zavolat do školky“. "
            "Rodinka Pro navrhne položky nákupu a jednorázové úkoly. Dospělí funkci zapínají dobrovolně; "
            "každý návrh můžete upravit a nic se neuloží bez vašeho potvrzení. "
            "AI návrhy fungují v českém, slovenském a anglickém rozhraní. Ruční zadávání je dál zdarma.",
        ),
        (
            "Pracovní kalendář: obsazenost z Google Kalendáře a Microsoft 365",
            "Pracovní obsazenost bez detailů schůzek",
            "Připojte Google Kalendář nebo pracovní či školní účet Microsoft 365, ať při plánování doprovodu "
            "víte, kdy je kdo zaneprázdněný. Přenášejí se jen bloky obsazenosti, ne názvy ani podrobnosti schůzek, "
            "a do pracovního kalendáře se nic nezapisuje. Sdílení bloků v rodinném kalendáři je volitelné. "
            "U Microsoft 365 může být potřeba souhlas správce organizace.",
        ),
    ),
    "sk": (
        (
            "Inteligentné pridávanie: návrhy úloh a nákupu z diktátu alebo textu",
            "Inteligentné pridávanie s AI",
            "Napíšte alebo na podporovanom zariadení nadiktujte napríklad „kúpiť mlieko a zajtra zavolať do škôlky“. "
            "Rodinka Pro navrhne položky nákupu a jednorazové úlohy. Dospelí funkciu zapínajú dobrovoľne; "
            "každý návrh môžete upraviť a nič sa neuloží bez potvrdenia. "
            "AI návrhy fungujú v českom, slovenskom a anglickom rozhraní. Ručné zadávanie je naďalej bezplatné.",
        ),
        (
            "Pracovný kalendár: obsadenosť z Kalendára Google a Microsoft 365",
            "Pracovná obsadenosť bez podrobností o stretnutiach",
            "Pripojte Kalendár Google alebo pracovné či školské konto Microsoft 365, aby ste pri plánovaní "
            "sprievodu vedeli, kto má v danom čase voľno. Prenášajú sa len bloky obsadenosti, nie názvy ani podrobnosti "
            "o stretnutiach, a do pracovného kalendára sa nič nezapisuje. Zdieľanie blokov v rodinnom kalendári "
            "je voliteľné. Pri Microsoft 365 môže byť potrebný súhlas správcu organizácie.",
        ),
    ),
    "en": (
        (
            "Smart Quick Add: turn text or dictation into task and shopping suggestions",
            "Smart Quick Add with AI",
            "Type, or dictate on a supported device, something like “buy milk and call the nursery tomorrow.” "
            "Rodinka Pro suggests shopping items and one-off tasks. It’s optional and for adults. "
            "Edit any suggestion before you confirm it; nothing is saved automatically. "
            "AI suggestions are available in the Czech, Slovak and English app interfaces. Manual entry remains free.",
        ),
        (
            "Work calendar: availability from Google Calendar and Microsoft 365",
            "Work availability without meeting details",
            "Connect Google Calendar or a Microsoft 365 work or school account so you can see who’s busy when "
            "arranging who takes the children to activities. Only busy time blocks are brought across, not meeting "
            "titles or details, and nothing is written back. Showing your blocks in the family calendar is optional. "
            "Microsoft 365 may require approval from your organisation’s administrator.",
        ),
    ),
    "de": (
        (
            "Intelligentes Hinzufügen: Aufgaben und Einkäufe aus Text oder Diktat",
            "Intelligentes Hinzufügen mit KI",
            "Schreib zum Beispiel „Milch kaufen und morgen in der Kita anrufen“ oder diktiere es "
            "auf einem unterstützten Gerät. Rodinka Pro schlägt Einkaufsartikel und einmalige Aufgaben vor. "
            "Die Funktion ist freiwillig und für Erwachsene. Du kannst jeden Vorschlag bearbeiten; gespeichert "
            "wird erst nach deiner Bestätigung. "
            "KI-Vorschläge gibt es in der tschechischen, slowakischen und englischen App-Oberfläche. Manuelle Einträge bleiben kostenlos.",
        ),
        (
            "Arbeitskalender: Verfügbarkeit aus Google Kalender und Microsoft 365",
            "Berufliche Verfügbarkeit ohne Termindetails",
            "Verbinde Google Kalender oder ein Geschäfts-, Schul- oder Unikonto von Microsoft 365, um beim "
            "Planen der Begleitung zu sehen, wer wann beschäftigt ist. Übernommen werden nur belegte Zeitblöcke, "
            "keine Titel oder Termindetails. In den Arbeitskalender wird nichts geschrieben. Ob deine Blöcke im "
            "Familienkalender angezeigt werden, entscheidest du selbst. Microsoft 365 kann eine Genehmigung der "
            "IT-Administration deiner Organisation erfordern.",
        ),
    ),
    "pl": (
        (
            "Inteligentne dodawanie: propozycje zadań i zakupów z tekstu lub dyktowania",
            "Inteligentne dodawanie z AI",
            "Wpisz albo podyktuj na obsługiwanym urządzeniu np. „kupić mleko i jutro zadzwonić do przedszkola”. "
            "Rodinka Pro zaproponuje pozycje na liście zakupów i jednorazowe zadania. To opcja dla dorosłych. "
            "Każdą propozycję można poprawić; nic nie zapisze się bez potwierdzenia. "
            "Propozycje AI są dostępne w czeskim, słowackim i angielskim interfejsie aplikacji. Ręczne dodawanie nadal jest bezpłatne.",
        ),
        (
            "Kalendarz służbowy: dostępność z Kalendarza Google i Microsoft 365",
            "Dostępność bez szczegółów spotkań",
            "Połącz Kalendarz Google albo konto służbowe lub szkolne Microsoft 365, by przy planowaniu, kto "
            "zaprowadzi dzieci na zajęcia, wiedzieć, kiedy kto jest zajęty. Rodinka pobiera tylko bloki zajętości, "
            "bez tytułów i szczegółów spotkań. Niczego nie zapisuje w kalendarzu służbowym. Wyświetlanie bloków "
            "w kalendarzu rodzinnym jest opcjonalne. Microsoft 365 może wymagać zgody administratora organizacji.",
        ),
    ),
}


# Keep off until the corresponding public mobile builds and store declarations
# are verified. These topics are independent of the two live Pro helpers above.
PHOTO_SHARE_MARKETING_ENABLED = False

PHOTO_SHARE_COPY = {
    "cs": (
        "Ze snímku do rodinného plánu",
        "V podporované mobilní verzi můžete do Rodinky sdílet třeba fotku pozvánky. Telefon načte text přímo "
        "v zařízení. I ve Free si vyberete úkol nebo aktivitu, návrh upravíte a potvrdíte. ",
        "V Rodince Pro můžete volitelně nechat AI navrhnout položky ze zkontrolovaného textu. AI návrhy fungují "
        "v českém, slovenském a anglickém rozhraní. Fotka se službě AI neposílá.",
    ),
    "sk": (
        "Zo snímky do rodinného plánu",
        "V podporovanej mobilnej verzii môžete do Rodinky zdieľať napríklad fotku pozvánky. Telefón načíta "
        "text priamo v zariadení. Aj vo Free si vyberiete úlohu alebo aktivitu, návrh upravíte a potvrdíte. ",
        "S Rodinkou Pro môžete voliteľne nechať AI navrhnúť položky zo skontrolovaného textu. AI návrhy "
        "fungujú v českom, slovenskom a anglickom rozhraní. Fotka sa neposiela službe AI.",
    ),
    "en": (
        "From a photo to the family plan",
        "In a supported mobile version, share a photo of an invitation with Rodinka. The phone reads its "
        "text on-device. Even on Free, you can choose a task or an event, edit the draft and confirm it. ",
        "With Rodinka Pro, you can optionally use AI to make suggestions from the text you’ve checked. "
        "AI suggestions are available in the Czech, Slovak and English app interfaces. The photo isn’t sent to the AI service.",
    ),
    "de": (
        "Vom Foto in den Familienplan",
        "Teile in einer unterstützten Mobilversion zum Beispiel das Foto einer Einladung mit Rodinka. Das "
        "Handy liest den Text auf dem Gerät aus. Auch mit Free kannst du eine Aufgabe oder einen Termin wählen, "
        "den Entwurf bearbeiten und bestätigen. ",
        "Mit Rodinka Pro kannst du die KI optional aus dem geprüften Text Vorschläge erstellen lassen. "
        "KI-Vorschläge gibt es in der tschechischen, slowakischen und englischen App-Oberfläche. "
        "Das Foto wird nicht an den KI-Dienst gesendet.",
    ),
    "pl": (
        "Ze zdjęcia do rodzinnego planu",
        "W obsługiwanej wersji mobilnej udostępnij Rodince np. zdjęcie zaproszenia. Telefon odczyta tekst na "
        "urządzeniu. Już w wersji Free wybierzesz zadanie lub wydarzenie, poprawisz szkic i go zatwierdzisz. ",
        "W Rodince Pro możesz opcjonalnie poprosić AI o propozycje na podstawie sprawdzonego tekstu. "
        "Propozycje AI są dostępne w czeskim, słowackim i angielskim interfejsie aplikacji. Zdjęcie nie jest "
        "wysyłane do usługi AI.",
    ),
}
