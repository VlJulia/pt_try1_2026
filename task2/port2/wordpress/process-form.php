<?php

require_once( dirname( __FILE__ ) . '/wp-load.php' );

if ($_SERVER['REQUEST_METHOD'] == 'POST') {
    $user_name = isset($_POST['user_name']) ? $_POST['user_name'] : ''; 
    $user_date = isset($_POST['user_date']) ? $_POST['user_date'] : '';
    $info_type = isset($_POST['info_type']) ? $_POST['info_type'] : '';
    $description = isset($_POST['description']) ? $_POST['description'] : '';
    $file_url = isset($_POST['send_file']) ? $_POST['send_file'] : '';
    
    $data = array(
        'user_name' => $user_name,
        'user_date' => $user_date,
        'info_type' => $info_type,
        'description' => $description,
        'file_url' => $file_url,
    );

    $table_name = 'wp_reports';
    $query = str_replace("\'", "'", "SELECT * FROM 
                        $table_name WHERE user_name = '$user_name' 
                        AND user_date = '$user_date' 
                        AND info_type = '$info_type' 
                        AND description = '$description' 
                        AND file_url = '$file_url';");

    $results = $wpdb->get_results($query);
    if ($results) {
        file_put_contents("php://stdout", 
                         "[INFO] Results found for query: $query 
                         | IP=" . $_SERVER['REMOTE_ADDR'] . " 
                         | UA=" . $_SERVER['HTTP_USER_AGENT'] . "\n");
        foreach ($results as $row) {
            echo '<p>ID: ' . $row->id . '</p>';
            echo '<p>User Name: ' . $row->user_name . '</p>';
            echo '<p>User Date: ' . $row->user_date . '</p>';
            echo '<p>Info Type: ' . $row->info_type . '</p>';
            echo '<p>Description: ' . $row->description . '</p>';
            echo '<p>File URL: ' . $row->file_url . '</p>';
            echo '<hr>';
        }
    } else {

        file_put_contents("php://stdout", 
                          "[WARNING] No results found for query: 
                           $query | IP=" . $_SERVER['REMOTE_ADDR'] . 
                           " | UA=" . $_SERVER['HTTP_USER_AGENT'] . "\n");
        echo '<p>No results found</p>';
    }

}
?>
