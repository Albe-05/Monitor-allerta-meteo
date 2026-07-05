import re
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path

from pypdf import PdfReader
from simplegmail import Gmail
from simplegmail.query import construct_query

gmail = Gmail()


def cleanFiles():
    """Rimouve i file più vecchi di due giorni"""

    while True:

        print("Pulisco i file vecchi")

        folder = Path(".")
        age = datetime.now() - timedelta(days=1)

        for file in folder.iterdir():
            if file.is_file() and file.suffix.lower() == ".pdf":
                data_modifica = datetime.fromtimestamp(file.stat().st_mtime)

                if data_modifica < age:
                    print(f"Elimino: {file.name} - modificato il {data_modifica}")
                    file.unlink()

        time.sleep(60 * 60 * 24)


def main():
    """Routine principale che verifica ogni x tempo la casella di posta per email con allegati che rispettano i criteri e verifica all'interno se vi sono allerte ed invia la mail in caso positivo"""

    while True:

        print("Controllo mail")

        global gmail

        fileToCheck = []

        messages = gmail.get_messages(
            query=construct_query({"newer_than": (1, "day"), "attachment": True})
        )

        for message in messages:

            for attm in message.attachments:

                if re.match(r"\d{7}\.pdf", attm.filename):
                    try:
                        attm.save()
                        fileToCheck.append(attm.filename)
                    except FileExistsError:
                        print(f"'{attm.filename}' già analizzato")

        for i in fileToCheck:
            print(
                f"Livello allerta oggi e domani rilevati: {pdfChecker(fileToCheck.pop())}"
            )

        time.sleep(60)


def pdfChecker(pdfName: str = r"test\test.pdf") -> tuple[int, int]:
    """Verifica allerta ed invia mail

    Args:
        pdfName (str, optional): Percorso pdf da verificare. Defaults to r"test\test.pdf".

    Returns:
        tuple[int, int]: Tuple con livello di allerta di (oggi, domani)
    """

    reader = PdfReader(pdfName)

    today = reader.pages[1].extract_text().lower()
    tomorrow = reader.pages[2].extract_text().lower()

    if "allerta prevista per" not in today and "allerta prevista per" not in tomorrow:
        today = reader.pages[5].extract_text().lower()
        tomorrow = reader.pages[6].extract_text().lower()

    today = today.split("\n")
    tomorrow = tomorrow.split("\n")

    dateToday = dates(today)
    dateTomorrow = dates(tomorrow)

    codeToday = checkCode(today)
    codeTomorrow = checkCode(tomorrow)

    if codeToday != 0:
        sendEmail(dateToday, codeToday, pdfName)

    elif codeTomorrow != 0:
        sendEmail(dateTomorrow, codeTomorrow, pdfName)

    return (codeToday, codeTomorrow)


def dates(day: list[str]) -> tuple[str, str, str]:
    """Trova la data dell'allerta

    Args:
        day (list[str]): Righe pagina pdf da controllare

    Raises:
        ValueError: Nel caso in cui non sia stato possibile individuare la data

    Returns:
        tuple[str, str, str]: Data in formato (gg, Mese, aaaa), es 1 Luglio 2025
    """

    dateStr = ""
    for i in day:
        if "oggi" in i or "domani" in i:
            dateStr = i.split("-")[1]

    if dateStr == "":
        raise ValueError("Date not found in the text")

    # espressione regex per estrarre la data
    datePattern = r"\b(?:lunedì|martedì|mercoledì|giovedì|venerdì|sabato|domenica)\s+(\d{1,2})\s+([a-z]+)\s+(\d{4})\b"

    regex = re.search(datePattern, dateStr)

    if regex:
        nDay = regex.group(1)
        month = regex.group(2).capitalize()
        year = regex.group(3)

        return (nDay, month, year)

    else:
        raise ValueError("Date not found in the text")


def checkCode(text: list[str]) -> int:
    """Verifica se per la zona vi sono allerte

    Args:
        text (list[str]): Righe pagina da verificare

    Returns:
        int: 0 se trovato nulla, 1 se arancione, 2 se rossa
    """

    for i in text:
        if "b3" in i:
            if "rossa" in i:
                return 2

            if "arancione" in i:
                return 1

    return 0


def sendEmail(date: tuple[str, str, str], code: int, fileName: str) -> None:
    """Invia email di allertamento

    Args:
        date (tuple[str, str, str]): Data dell'allerta
        code (int): Livello di allerta (1 o 2)
        fileName (str): Nome del file PDF da allegare
    """

    global gmail

    params: dict[str, str | bool | list] = {
        "to": "example@gmail.com",
        "sender": "example@gmail.com",
        "subject": f"Allerta meteo rilevata per il {date[0]} {date[1].capitalize()} {date[2]}",
        "msg_html": f"""<h1 style="color:red">Livello di allerta {"Arancione" if code == 1 else "Rossa"} rilevato per la zona <u>B3</u></h1><br /><p>Controlla l'allegato per maggiori dettagli</p><p>Automatic detection system, in caso di problemi tecnici contattare: <a href="mailto:alberto.zarpellon@cribassanodelgrappa.it">alberto.zarpellon@cribassanodelgrappa.it</a></p>""",
        "msg_plain": f"Livello di allerta {'Arancione' if code == 1 else 'Rossa'}\n\nControlla l'allegato per maggiori dettagli",
        "signature": True,
        "attachments": [fileName],
    }

    gmail.send_message(**params)  # type: ignore

    print("Email inviata")


main_routine = threading.Thread(target=main)
cleaning_routine = threading.Thread(target=cleanFiles)

main_routine.start()
cleaning_routine.start()

main_routine.join()
cleaning_routine.join()
