import ranking_view
import ranking_web
import crud_scores
import datos_prueba

import threading
def main():
    
    t1 = threading.Thread(target = ranking_web.main, daemon=True)
    t2 = threading.Thread(target= crud_scores.main )
    
    t2.start()
    t1.start()
    t2.join()


if __name__ == "__main__":
    main()