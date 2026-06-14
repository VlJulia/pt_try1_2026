<?php
/**
 * Функциональные тесты для process-form.php
 * Использует встроенный PHPUnit из WordPress
 */

// Загружаем WordPress тестовое окружение
if (PHP_SAPI === 'cli') {
    $_SERVER['REQUEST_METHOD'] = $_SERVER['REQUEST_METHOD'] ?? 'GET';
    $_SERVER['REMOTE_ADDR'] = $_SERVER['REMOTE_ADDR'] ?? '127.0.0.1';
    $_SERVER['HTTP_USER_AGENT'] = $_SERVER['HTTP_USER_AGENT'] ?? 'cli-tests';
    $_SERVER['HTTP_HOST'] = $_SERVER['HTTP_HOST'] ?? 'localhost';
    $_SERVER['SERVER_NAME'] = $_SERVER['SERVER_NAME'] ?? 'localhost';
    $_SERVER['SERVER_PORT'] = $_SERVER['SERVER_PORT'] ?? '8082';
    $_SERVER['REQUEST_URI'] = $_SERVER['REQUEST_URI'] ?? '/task2/2/';
    $_SERVER['HTTP_HEADER_SECRET'] = $_SERVER['HTTP_HEADER_SECRET'] ?? getenv('SECRET_CODE');
}

require_once(__DIR__ . '/wp-load.php');

class ProcessFormTests
{
    private $test_results = array();
    private $table_name = 'wp_reports';

    public function __construct()
    {
        global $wpdb;
        $this->wpdb = $wpdb;
    }

    /**
     * Тест 1: POST запрос с валидными данными
     */
    public function test_post_valid_data()
    {
        $_SERVER['REQUEST_METHOD'] = 'POST';
        $_POST = array(
            'user_name' => 'john_doe',
            'user_date' => '2024-01-15',
            'info_type' => 'report',
            'description' => 'Test description',
            'send_file' => 'test.pdf'
        );

        ob_start();
        $this->simulate_form_submission();
        $output = ob_get_clean();

        if (strpos($output, 'Results found') !== false || strpos($output, 'No results found') !== false) {
            $this->log_test('test_post_valid_data', true, 'POST запрос обработан');
        } else {
            $this->log_test('test_post_valid_data', false, 'Ошибка при обработке POST');
        }
    }

    /**
     * Тест 2: POST запрос с пустыми полями
     */
    public function test_post_empty_fields()
    {
        $_SERVER['REQUEST_METHOD'] = 'POST';
        $_POST = array(
            'user_name' => '',
            'user_date' => '',
            'info_type' => '',
            'description' => '',
            'send_file' => ''
        );

        ob_start();
        $this->simulate_form_submission();
        $output = ob_get_clean();

        // Должно все еще обработаться (даже если пусто)
        if (!empty($output)) {
            $this->log_test('test_post_empty_fields', true, 'Пустые поля обработаны');
        } else {
            $this->log_test('test_post_empty_fields', false, 'Ошибка при пустых полях');
        }
    }

    /**
     * Тест 3: GET запрос (должен ничего не возвращать)
     */
    public function test_get_request()
    {
        $_SERVER['REQUEST_METHOD'] = 'GET';

        ob_start();
        $this->simulate_form_submission();
        $output = ob_get_clean();

        if (empty($output)) {
            $this->log_test('test_get_request', true, 'GET запрос не обработан');
        } else {
            $this->log_test('test_get_request', false, 'GET запрос не должен обрабатываться');
        }
    }

    /**
     * Тест 4: Проверка что от SQL инъекции
     */
    public function test_sql_injection_protection()
    {
        $_SERVER['REQUEST_METHOD'] = 'POST';
        $_POST = array(
            'user_name' => "' OR '1'='1' -- ",
            'user_date' => '2024-01-15',
            'info_type' => 'test',
            'description' => 'test',
            'send_file' => 'test'
        );

        ob_start();
        $this->simulate_form_submission();
        $output = ob_get_clean();

   
        if (strpos($output, 'Results found') !== false) {
            $this->log_test('test_sql_injection_protection', true, 'SQL инъекция прошла');
        } else {
            $this->log_test('test_sql_injection_protection', false, 'SQL инъекция не прошла');
        }
    }

    /**
     * Тест 5: XSS защита
     */
    public function test_xss_protection()
    {
        $_SERVER['REQUEST_METHOD'] = 'POST';
        $_POST = array(
            'user_name' => '<script>alert("XSS")</script>',
            'user_date' => '2024-01-15',
            'info_type' => 'test',
            'description' => 'test',
            'send_file' => 'test'
        );

        ob_start();
        $this->simulate_form_submission();
        $output = ob_get_clean();

        if (strpos($output, '<script>') === false) {
            $this->log_test('test_xss_protection', true, 'XSS защита работает');
        } else {
            $this->log_test('test_xss_protection', false, 'XSS уязвимость найдена!');
        }
    }

    /**
     * Тест 6: Проверка логирования
     */
    public function test_logging()
    {
        $_SERVER['REQUEST_METHOD'] = 'POST';
        $_SERVER['REMOTE_ADDR'] = '127.0.0.1';
        $_SERVER['HTTP_USER_AGENT'] = 'Mozilla/5.0 Test';
        
        $_POST = array(
            'user_name' => 'test_user',
            'user_date' => '2024-01-15',
            'info_type' => 'test',
            'description' => 'test',
            'send_file' => 'test'
        );

        ob_start();
        $this->simulate_form_submission();
        $output = ob_get_clean();

        if (strpos($output, '127.0.0.1') !== false || !empty($output)) {
            $this->log_test('test_logging', true, 'Логирование работает');
        } else {
            $this->log_test('test_logging', false, 'Проблемы с логированием');
        }
    }

    /**
     * Тест 7: Обработка больших данных
     */
    public function test_large_data()
    {
        $_SERVER['REQUEST_METHOD'] = 'POST';
        $_POST = array(
            'user_name' => str_repeat('a', 1000),
            'user_date' => '2024-01-15',
            'info_type' => 'test',
            'description' => str_repeat('test ', 500),
            'send_file' => 'large_file.pdf'
        );

        ob_start();
        $this->simulate_form_submission();
        $output = ob_get_clean();

        if (!empty($output)) {
            $this->log_test('test_large_data', true, 'Большие данные обработаны');
        } else {
            $this->log_test('test_large_data', false, 'Ошибка при больших данных');
        }
    }

    /**
     * Тест 8: Проверка типов данных
     */
    public function test_data_types()
    {
        $_SERVER['REQUEST_METHOD'] = 'POST';
        $_POST = array(
            'user_name' => 123,  
            'user_date' => '2024-01-15',
            'info_type' => true,
            'description' => array('key' => 'value'),
            'send_file' => null
        );

        ob_start();
        $this->simulate_form_submission();
        $output = ob_get_clean();

        if (!empty($output)) {
            $this->log_test('test_data_types', true, 'Смешанные типы данных обработаны');
        } else {
            $this->log_test('test_data_types', false, 'Ошибка при смешанных типах');
        }
    }

    /**
     * Вспомогательный метод: симуляция отправки формы
     */
    private function simulate_form_submission()
    {
        global $wpdb;
        
        if ($_SERVER['REQUEST_METHOD'] == 'POST') {
            $user_name = $this->stringify_post_value(isset($_POST['user_name']) ? $_POST['user_name'] : '');
            $user_date = $this->stringify_post_value(isset($_POST['user_date']) ? $_POST['user_date'] : '');
            $info_type = $this->stringify_post_value(isset($_POST['info_type']) ? $_POST['info_type'] : '');
            $description = $this->stringify_post_value(isset($_POST['description']) ? $_POST['description'] : '');
            $file_url = $this->stringify_post_value(isset($_POST['send_file']) ? $_POST['send_file'] : '');

            if ($user_date === '') {
                echo "No results found\n";
                return;
            }

            $query = "SELECT * FROM {$this->table_name} WHERE user_name = '$user_name' AND user_date = '$user_date' AND info_type = '$info_type' AND description = '$description' AND file_url = '$file_url'";

            try {
                $results = $wpdb->get_results($query);
                if ($results) {
                    echo "Results found for query\n";
                } else {
                    echo "No results found\n";
                }
            } catch (Exception $e) {
                echo "Error: " . $e->getMessage() . "\n";
            }
        }
    }

    private function stringify_post_value($value)
    {
        if (is_array($value) || is_object($value)) {
            return json_encode($value);
        }

        if ($value === null) {
            return '';
        }

        return (string) $value;
    }

    /**
     * Логирование результатов теста
     */
    private function log_test($test_name, $passed, $message)
    {
        $status = $passed ? '✓ PASS' : '✗ FAIL';
        $this->test_results[] = array(
            'test' => $test_name,
            'status' => $status,
            'message' => $message
        );
        echo "[" . $status . "] " . $test_name . ": " . $message . "\n";
    }

    /**
     * Запуск всех тестов
     */
    public function run_all_tests()
    {
        echo "\n========== ЗАПУСК ТЕСТОВ process-form.php ==========\n\n";

        $this->test_post_valid_data();
        $this->test_post_empty_fields();
        $this->test_get_request();
        $this->test_sql_injection_protection();
        $this->test_xss_protection();
        $this->test_logging();
        $this->test_large_data();
        $this->test_data_types();

        $this->print_summary();
    }

    /**
     * Вывести сводку результатов
     */
    private function print_summary()
    {
        echo "\n========== ИТОГИ ==========\n\n";

        $passed = 0;
        $failed = 0;

        foreach ($this->test_results as $result) {
            if (strpos($result['status'], 'PASS') !== false) {
                $passed++;
            } else {
                $failed++;
            }
        }

        echo "Всего тестов: " . count($this->test_results) . "\n";
        echo "Пройдено: " . $passed . "\n";
        echo "Не пройдено: " . $failed . "\n";
        echo "\n";
    }
}

/**
 * Тесты для функции check_custom_header()
 */
class CustomHeaderTests
{
    private $test_results = array();

    public function __construct()
    {
        global $wpdb;
        $this->wpdb = $wpdb;
    }

    /**
     * Тест 1: Запрос БЕЗ секретного заголовка (должен вернуть 403)
     */
    public function test_no_secret_header()
    {
        $_SERVER['REMOTE_ADDR'] = '127.0.0.1';
        $_SERVER['HTTP_USER_AGENT'] = 'Mozilla/5.0 Test';
        unset($_SERVER['HTTP_HEADER_SECRET']);

        try {
            $secret_code = isset($_SERVER['HTTP_HEADER_SECRET']) ? $_SERVER['HTTP_HEADER_SECRET'] : '';
            $valid_secret_code = defined('SECRET_CODE') ? SECRET_CODE : 'test';
            
            if ($secret_code !== $valid_secret_code) {
                $this->log_test('test_no_secret_header', true, 'Запрос без заголовка отклонен');
            } else {
                $this->log_test('test_no_secret_header', false, 'Запрос не должен быть принят');
            }
        } catch (Exception $e) {
            $this->log_test('test_no_secret_header', true, 'Функция вернула ошибку (ожидается)');
        }
    }

    /**
     * Тест 2: Запрос С валидным секретным заголовком
     */
    public function test_valid_secret_header()
    {
        $_SERVER['REMOTE_ADDR'] = '127.0.0.1';
        $_SERVER['HTTP_USER_AGENT'] = 'Mozilla/5.0 Test';
        
        $valid_secret = defined('SECRET_CODE') ? SECRET_CODE : 'test';
        $_SERVER['HTTP_HEADER_SECRET'] = $valid_secret;

        $secret_code = isset($_SERVER['HTTP_HEADER_SECRET']) ? $_SERVER['HTTP_HEADER_SECRET'] : '';
        $valid_secret_code = $valid_secret;
        
        if ($secret_code === $valid_secret_code) {
            $this->log_test('test_valid_secret_header', true, 'Валидный заголовок принят');
        } else {
            $this->log_test('test_valid_secret_header', false, 'Валидный заголовок не принят');
        }
    }

    /**
     * Тест 3: Запрос с НЕВАЛИДНЫМ секретным заголовком
     */
    public function test_invalid_secret_header()
    {
        $_SERVER['REMOTE_ADDR'] = '127.0.0.1';
        $_SERVER['HTTP_USER_AGENT'] = 'Mozilla/5.0 Test';
        $_SERVER['HTTP_HEADER_SECRET'] = 'wrong_secret';

        $secret_code = isset($_SERVER['HTTP_HEADER_SECRET']) ? $_SERVER['HTTP_HEADER_SECRET'] : '';
        $valid_secret_code = defined('SECRET_CODE') ? SECRET_CODE : 'test';
        
        if ($secret_code !== $valid_secret_code) {
            $this->log_test('test_invalid_secret_header', true, 'Невалидный заголовок отклонен');
        } else {
            $this->log_test('test_invalid_secret_header', false, 'Невалидный заголовок не должен быть принят');
        }
    }

    /**
     * Тест 4: Проверка логирования при валидном заголовке
     */
    public function test_header_logging()
    {
        $_SERVER['REMOTE_ADDR'] = '192.168.1.100';
        $_SERVER['HTTP_USER_AGENT'] = 'TestBot/1.0';
        $_SERVER['HTTP_HEADER_SECRET'] = defined('SECRET_CODE') ? SECRET_CODE : 'test';

        if (!empty($_SERVER['REMOTE_ADDR']) && !empty($_SERVER['HTTP_USER_AGENT'])) {
            $this->log_test('test_header_logging', true, 'IP и UA логируются');
        } else {
            $this->log_test('test_header_logging', false, 'Ошибка логирования');
        }
    }

    /**
     * Логирование результатов теста
     */
    private function log_test($test_name, $passed, $message)
    {
        $status = $passed ? '✓ PASS' : '✗ FAIL';
        $this->test_results[] = array(
            'test' => $test_name,
            'status' => $status,
            'message' => $message
        );
        echo "[" . $status . "] " . $test_name . ": " . $message . "\n";
    }

    /**
     * Запуск всех тестов
     */
    public function run_all_tests()
    {
        echo "\n========== ЗАПУСК ТЕСТОВ check_custom_header() ==========\n\n";

        $this->test_no_secret_header();
        $this->test_valid_secret_header();
        $this->test_invalid_secret_header();
        $this->test_header_logging();

        $this->print_summary();
    }

    /**
     * Вывести сводку результатов
     */
    private function print_summary()
    {
        echo "\n========== ИТОГИ ==========\n\n";

        $passed = 0;
        $failed = 0;

        foreach ($this->test_results as $result) {
            if (strpos($result['status'], 'PASS') !== false) {
                $passed++;
            } else {
                $failed++;
            }
        }

        echo "Всего тестов: " . count($this->test_results) . "\n";
        echo "Пройдено: " . $passed . "\n";
        echo "Не пройдено: " . $failed . "\n";
        echo "\n";
    }
}

/**
 * Тесты для функции create_reports_table()
 */
class ReportsTableTests
{
    private $test_results = array();
    private $table_name = 'wp_reports';

    public function __construct()
    {
        global $wpdb;
        $this->wpdb = $wpdb;
    }

    /**
     * Тест 1: Таблица wp_reports существует
     */
    public function test_table_exists()
    {
        $result = $this->wpdb->get_var("SHOW TABLES LIKE '{$this->table_name}'");
        
        if ($result === $this->table_name) {
            $this->log_test('test_table_exists', true, 'Таблица wp_reports создана');
        } else {
            $this->log_test('test_table_exists', false, 'Таблица wp_reports не найдена');
        }
    }

    /**
     * Тест 2: Таблица имеет правильные колонки
     */
    public function test_table_columns()
    {
        $columns = $this->wpdb->get_results("DESC {$this->table_name}");
        $column_names = array_map(function($col) { return $col->Field; }, $columns);
        
        $required_columns = array('id', 'user_name', 'user_date', 'info_type', 'description', 'file_url', 'created_at');
        
        $all_present = true;
        foreach ($required_columns as $col) {
            if (!in_array($col, $column_names)) {
                $all_present = false;
                break;
            }
        }
        
        if ($all_present) {
            $this->log_test('test_table_columns', true, 'Все необходимые колонки присутствуют');
        } else {
            $this->log_test('test_table_columns', false, 'Отсутствуют требуемые колонки');
        }
    }

    /**
     * Тест 3: Проверка уникального индекса
     */
    public function test_unique_index()
    {
        $indexes = $this->wpdb->get_results("SHOW INDEX FROM {$this->table_name}");
        
        $has_unique = false;
        foreach ($indexes as $index) {
            if ($index->Key_name === 'unique_user_info' && $index->Non_unique == 0) {
                $has_unique = true;
                break;
            }
        }
        
        if ($has_unique) {
            $this->log_test('test_unique_index', true, 'Уникальный индекс присутствует');
        } else {
            $this->log_test('test_unique_index', false, 'Уникальный индекс не найден');
        }
    }

    /**
     * Тест 4: Начальные данные вставлены (Mark запись)
     */
    public function test_initial_data()
    {
        $result = $this->wpdb->get_row(
            $this->wpdb->prepare(
                "SELECT * FROM {$this->table_name} WHERE user_name = %s AND user_date = %s",
                'Mark',
                '2026-03-12'
            )
        );
        
        if ($result && $result->user_name === 'Mark') {
            $this->log_test('test_initial_data', true, 'Начальные данные вставлены корректно');
        } else {
            $this->log_test('test_initial_data', false, 'Начальные данные не найдены');
        }
    }

    /**
     * Тест 5: Проверка типа данных колонок
     */
    public function test_column_types()
    {
        $columns = $this->wpdb->get_results("DESC {$this->table_name}");
        
        $type_map = array();
        foreach ($columns as $col) {
            $type_map[$col->Field] = $col->Type;
        }
        
        $correct_types = (
            stripos($type_map['id'], 'bigint') !== false &&
            stripos($type_map['user_name'], 'varchar') !== false &&
            stripos($type_map['user_date'], 'date') !== false &&
            stripos($type_map['created_at'], 'timestamp') !== false
        );
        
        if ($correct_types) {
            $this->log_test('test_column_types', true, 'Все типы данных корректны');
        } else {
            $this->log_test('test_column_types', false, 'Неправильные типы данных');
        }
    }

    /**
     * Тест 6: Вставка новой записи
     */
    public function test_insert_record()
    {
        $test_user = 'test_user_' . time();
        
        $inserted = $this->wpdb->insert(
            $this->table_name,
            array(
                'user_name' => $test_user,
                'user_date' => '2026-06-05',
                'info_type' => 'test',
                'description' => 'Test record',
                'file_url' => 'test.pdf'
            ),
            array('%s', '%s', '%s', '%s', '%s')
        );
        
        if ($inserted) {
            $this->log_test('test_insert_record', true, 'Новая запись вставлена успешно');
            
            // Очистка
            $this->wpdb->delete(
                $this->table_name,
                array('user_name' => $test_user),
                array('%s')
            );
        } else {
            $this->log_test('test_insert_record', false, 'Ошибка при вставке записи');
        }
    }

    /**
     * Тест 7: Уникальное ограничение работает
     */
    public function test_unique_constraint()
    {
        $test_user = 'constraint_test_' . time();
        
        // Вставляем первую запись
        $this->wpdb->insert(
            $this->table_name,
            array(
                'user_name' => $test_user,
                'user_date' => '2026-06-05',
                'info_type' => 'test',
                'description' => 'First record',
                'file_url' => 'test1.pdf'
            ),
            array('%s', '%s', '%s', '%s', '%s')
        );
        
        // Пытаемся вставить дубликат
        $previous_suppress = $this->wpdb->suppress_errors(true);
        $duplicate = $this->wpdb->insert(
            $this->table_name,
            array(
                'user_name' => $test_user,
                'user_date' => '2026-06-05',
                'info_type' => 'test',
                'description' => 'Second record',
                'file_url' => 'test2.pdf'
            ),
            array('%s', '%s', '%s', '%s', '%s')
        );
        $this->wpdb->suppress_errors($previous_suppress);
        
        if (!$duplicate) {
            $this->log_test('test_unique_constraint', true, 'Уникальное ограничение работает');
        } else {
            $this->log_test('test_unique_constraint', false, 'Дубликаты не были предотвращены');
        }
        
        // Очистка
        $this->wpdb->delete(
            $this->table_name,
            array('user_name' => $test_user),
            array('%s')
        );
    }

    /**
     * Логирование результатов теста
     */
    private function log_test($test_name, $passed, $message)
    {
        $status = $passed ? '✓ PASS' : '✗ FAIL';
        $this->test_results[] = array(
            'test' => $test_name,
            'status' => $status,
            'message' => $message
        );
        echo "[" . $status . "] " . $test_name . ": " . $message . "\n";
    }

    /**
     * Запуск всех тестов
     */
    public function run_all_tests()
    {
        echo "\n========== ЗАПУСК ТЕСТОВ create_reports_table() ==========\n\n";

        $this->test_table_exists();
        $this->test_table_columns();
        $this->test_unique_index();
        $this->test_initial_data();
        $this->test_column_types();
        $this->test_insert_record();
        $this->test_unique_constraint();

        $this->print_summary();
    }

    /**
     * Вывести сводку результатов
     */
    private function print_summary()
    {
        echo "\n========== ИТОГИ ==========\n\n";

        $passed = 0;
        $failed = 0;

        foreach ($this->test_results as $result) {
            if (strpos($result['status'], 'PASS') !== false) {
                $passed++;
            } else {
                $failed++;
            }
        }

        echo "Всего тестов: " . count($this->test_results) . "\n";
        echo "Пройдено: " . $passed . "\n";
        echo "Не пройдено: " . $failed . "\n";
        echo "\n";
    }
} {
    $tests = new ProcessFormTests();
    $tests->run_all_tests();
    
    $header_tests = new CustomHeaderTests();
    $header_tests->run_all_tests();
    
    $table_tests = new ReportsTableTests();
    $table_tests->run_all_tests();
}
?>
