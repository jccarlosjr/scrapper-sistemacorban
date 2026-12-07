import threading
import queue
import time

from selenium.common.exceptions import WebDriverException

from .selenium_driver import init_driver, close_driver
from .utils import search_by_cpf, login, search_by_cpf_siape


task_queue = queue.Queue()
driver_lock = threading.Lock()
worker_started = False

IDLE_TIMEOUT = 60000  # 10 minutos
last_activity = None


def selenium_worker():
    global last_activity

    driver = None

    while True:
        try:
            task_type, cpf, callback = task_queue.get(timeout=15)
        except queue.Empty:
            if driver and last_activity and (time.time() - last_activity > IDLE_TIMEOUT):
                with driver_lock:
                    close_driver()
                    driver = None
                    last_activity = None
            continue

        with driver_lock:
            try:
                if not driver:
                    driver = init_driver()

                try:
                    if task_type == "inss":
                        resultado = search_by_cpf(driver, cpf)

                    elif task_type == "siape":
                        resultado = search_by_cpf_siape(driver, cpf)

                    else:
                        raise ValueError(f"Tipo inválido: {task_type}")

                except WebDriverException:
                    login(driver)

                    if task_type == "inss":
                        resultado = search_by_cpf(driver, cpf)
                    else:
                        resultado = search_by_cpf_siape(driver, cpf)

                last_activity = time.time()
                callback(resultado, None)

            except Exception as e:
                callback(None, "Tente novamente")

        task_queue.task_done()
        time.sleep(1)


def start_worker():
    global worker_started

    if worker_started:
        return

    thread = threading.Thread(
        target=selenium_worker,
        daemon=True
    )
    thread.start()

    worker_started = True
