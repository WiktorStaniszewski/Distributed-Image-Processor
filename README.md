**📋 Opis projektu**
Projekt implementuje system oparty na architekturze mikrousług (Microservices), przeznaczony do asynchronicznego przetwarzania plików graficznych.
System rozwiązuje problem blokowania interfejsu użytkownika podczas długotrwałych operacji. Klient zleca zadanie do API, które trafia do kolejki komunikatów, a następnie jest przetwarzane w tle przez skalowalne jednostki robocze (Workery).

*✨ Główne funkcjonalności*
   Pobieranie plików graficznych z lokalnego wolumenu.
   Konwersja obrazu do skali szarości.
   Nałożenie filtra rozmycia (Gaussian Blur).
   Zapisanie przetworzonego obrazu na dysku.

*🛠️ Wykorzystane technologie*
   Python
   Flask (REST API)
   Pillow (przetwarzanie obrazów)
   RabbitMQ – broker wiadomości
   Redis – przechowywanie statusów zadań
   Docker & Docker Compose – konteneryzacja i orkiestracja

*🚀 Instrukcja uruchomienia*
   **Krok 1: Przygotowanie folderów**
      W głównym katalogu projektu (obok pliku README.md) upewnij się, że istnieją dwa foldery:
      dane_wejsciowe
         → Umieść tutaj pliki graficzne do przetworzenia (np. test1.jpg)
      wyniki
         → Folder powinien być pusty – tutaj pojawią się pliki wynikowe
   **Krok 2: Uruchomienie systemu**
      W terminalu, w katalogu projektu, uruchom całą infrastrukturę:
      docker-compose up --build

*Poczekaj, aż w logach pojawią się komunikaty:*
   [*] Worker startuje...
   [*] Czekam na wiadomości.

## Nie zamykaj tego terminala – służy on do podglądu logów i pracy systemu.


*💻 Instrukcja dla klienta (wysyłanie zleceń)*
   Do wysyłania zleceń użyj drugiego okna terminala (PowerShell lub CMD).

*1️⃣ Przetworzenie pojedynczego obrazu*
   Załóżmy, że w folderze dane_wejsciowe znajduje się plik test1.jpg.

*W PowerShell uruchom:*
   curl.exe -X POST http://localhost:5000/process -H "Content-Type: application/json" -d "{\"image_name\": \"test1.jpg\"}"


*Oczekiwany efekt:*
   Terminal zwróci task_id
   W folderze wyniki pojawi się plik processed_test1.jpg

*2️⃣ Sprawdzenie statusu zadania*
   Aby sprawdzić status przetwarzania:
   curl.exe http://localhost:5000/status/<TASK_ID>


*Możliwe statusy:*
   queued
   processing
   completed
   failed

**🏆 Demonstracja skalowania**
   Celem demonstracji jest pokazanie równoległego przetwarzania zadań przez wiele workerów.

*Kroki:*
   **Zatrzymaj system (Ctrl + C w pierwszym terminalu).**

   **Uruchom system z trzema workerami:**

   **docker-compose up --scale worker=3**

   **Umieść w folderze dane_wejsciowe trzy pliki:**
      test1.jpg
      test2.jpg
      test3.jpg

   **W PowerShell wykonaj skrypt wysyłający trzy zlecenia niemal jednocześnie:**
   $pliki = @("test1.jpg", "test2.jpg", "test3.jpg")
   foreach ($plik in $pliki) {
      curl.exe -X POST http://localhost:5000/process `
      -H "Content-Type: application/json" `
      -d "{`"image_name`": `"$plik`"}"
   }

*Obserwacja:*
   W logach zobaczysz, że:
      worker-1
      worker-2
      worker-3
   przetwarzają zadania równolegle, co potwierdza skalowalność systemu.

*⚙️ Architektura techniczna*
   # API (Producer)
   # Serwer REST oparty na Flasku. Przyjmuje żądania HTTP, generuje task_id i wysyła komunikaty do RabbitMQ.
   # RabbitMQ (Broker)
   # Kolejka zadań. Buforuje wiadomości i zapewnia niezawodność przetwarzania.
   # Worker (Consumer)
   # Kontener nasłuchujący kolejki. Przetwarza obrazy przy użyciu biblioteki Pillow i zapisuje wynik.
   # Redis (State Store)
   # Przechowuje statusy zadań oraz informacje o błędach.
   # Docker Volumes
   # Mapują foldery dane_wejsciowe i wyniki z hosta do kontenerów, umożliwiając trwały zapis plików.