
1. Скачать https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce?resource=download. Создать папку data/olist/ куда извлечь 9 csv файлов.
2. Загрузка данных из scv в postgres скриптом.
3. Загрузка данных из postgres в fork minio (silo) с помощью spark job postgres_to_minio. Данные по заказам партицируем по дате (год + месяц). write_bronze() — записывает данные в SILO в Parquet со сжатием Snappy. 
<img width="945" height="538" alt="image" src="https://github.com/user-attachments/assets/ef6c4840-24e9-47d0-aa58-c9532e712c75" />
<img width="940" height="590" alt="image" src="https://github.com/user-attachments/assets/80d54d78-59c9-4962-b839-f1c203751594" />
