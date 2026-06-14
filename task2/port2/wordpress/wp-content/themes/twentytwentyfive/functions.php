<?php
/**
 * Twenty Twenty-Five functions and definitions.
 *
 * @link https://developer.wordpress.org/themes/basics/theme-functions/
 *
 * @package WordPress
 * @subpackage Twenty_Twenty_Five
 * @since Twenty Twenty-Five 1.0
 */

// Adds theme support for post formats.
if ( ! function_exists( 'twentytwentyfive_post_format_setup' ) ) :
	/**
	 * Adds theme support for post formats.
	 *
	 * @since Twenty Twenty-Five 1.0
	 *
	 * @return void
	 */
	function twentytwentyfive_post_format_setup() {
		add_theme_support( 'post-formats', array( 'aside', 'audio', 'chat', 'gallery', 'image', 'link', 'quote', 'status', 'video' ) );
	}
endif;
add_action( 'after_setup_theme', 'twentytwentyfive_post_format_setup' );

// Enqueues editor-style.css in the editors.
if ( ! function_exists( 'twentytwentyfive_editor_style' ) ) :
	/**
	 * Enqueues editor-style.css in the editors.
	 *
	 * @since Twenty Twenty-Five 1.0
	 *
	 * @return void
	 */
	function twentytwentyfive_editor_style() {
		add_editor_style( get_parent_theme_file_uri( 'assets/css/editor-style.css' ) );
	}
endif;
add_action( 'after_setup_theme', 'twentytwentyfive_editor_style' );

// Enqueues style.css on the front.
if ( ! function_exists( 'twentytwentyfive_enqueue_styles' ) ) :
	/**
	 * Enqueues style.css on the front.
	 *
	 * @since Twenty Twenty-Five 1.0
	 *
	 * @return void
	 */
	function twentytwentyfive_enqueue_styles() {
		wp_enqueue_style(
			'twentytwentyfive-style',
			get_parent_theme_file_uri( 'style.css' ),
			array(),
			wp_get_theme()->get( 'Version' )
		);
	}
endif;
add_action( 'wp_enqueue_scripts', 'twentytwentyfive_enqueue_styles' );

// Registers custom block styles.
if ( ! function_exists( 'twentytwentyfive_block_styles' ) ) :
	/**
	 * Registers custom block styles.
	 *
	 * @since Twenty Twenty-Five 1.0
	 *
	 * @return void
	 */
	function twentytwentyfive_block_styles() {
		register_block_style(
			'core/list',
			array(
				'name'         => 'checkmark-list',
				'label'        => __( 'Checkmark', 'twentytwentyfive' ),
				'inline_style' => '
				ul.is-style-checkmark-list {
					list-style-type: "\2713";
				}

				ul.is-style-checkmark-list li {
					padding-inline-start: 1ch;
				}',
			)
		);
	}
endif;
add_action( 'init', 'twentytwentyfive_block_styles' );

// Registers pattern categories.
if ( ! function_exists( 'twentytwentyfive_pattern_categories' ) ) :
	/**
	 * Registers pattern categories.
	 *
	 * @since Twenty Twenty-Five 1.0
	 *
	 * @return void
	 */
	function twentytwentyfive_pattern_categories() {

		register_block_pattern_category(
			'twentytwentyfive_page',
			array(
				'label'       => __( 'Pages', 'twentytwentyfive' ),
				'description' => __( 'A collection of full page layouts.', 'twentytwentyfive' ),
			)
		);

		register_block_pattern_category(
			'twentytwentyfive_post-format',
			array(
				'label'       => __( 'Post formats', 'twentytwentyfive' ),
				'description' => __( 'A collection of post format patterns.', 'twentytwentyfive' ),
			)
		);
	}
endif;
add_action( 'init', 'twentytwentyfive_pattern_categories' );

// Registers block binding sources.
if ( ! function_exists( 'twentytwentyfive_register_block_bindings' ) ) :
	/**
	 * Registers the post format block binding source.
	 *
	 * @since Twenty Twenty-Five 1.0
	 *
	 * @return void
	 */
	function twentytwentyfive_register_block_bindings() {
		register_block_bindings_source(
			'twentytwentyfive/format',
			array(
				'label'              => _x( 'Post format name', 'Label for the block binding placeholder in the editor', 'twentytwentyfive' ),
				'get_value_callback' => 'twentytwentyfive_format_binding',
			)
		);
	}
endif;
add_action( 'init', 'twentytwentyfive_register_block_bindings' );

// Registers block binding callback function for the post format name.
if ( ! function_exists( 'twentytwentyfive_format_binding' ) ) :
	/**
	 * Callback function for the post format name block binding source.
	 *
	 * @since Twenty Twenty-Five 1.0
	 *
	 * @return string|void Post format name, or nothing if the format is 'standard'.
	 */
	function twentytwentyfive_format_binding() {
		$post_format_slug = get_post_format();

		if ( $post_format_slug && 'standard' !== $post_format_slug ) {
			return get_post_format_string( $post_format_slug );
		}
	}
endif;


function check_custom_header() {
	$attempts = isset($_COOKIE['attempts']) ? intval($_COOKIE['attempts']) : 0;
	if ($attempts >= 3) {
    	wp_die("Too many attempts");
	}
	setcookie("attempts", $attempts + 1);
	error_log(
		"[INFO] Checking for custom HTTP header | IP=" . 
		$_SERVER['REMOTE_ADDR'] . 
		" | UA=" . 
		$_SERVER['HTTP_USER_AGENT'],
	);
	$secret_code = isset($_SERVER['HTTP_HEADER_SECRET']) ? $_SERVER['HTTP_HEADER_SECRET'] : '';
	$valid_secret_code = SECRET_CODE;
	if ($secret_code === $valid_secret_code) {
		error_log(
			"[INFO] Valid secret code provided | IP=" . 
			$_SERVER['REMOTE_ADDR'] . 
			" | UA=" . 
			$_SERVER['HTTP_USER_AGENT'],
			3,
			"/proc/self/fd/2"
			);
		return;
	} else {
		error_log(
			"[WARNING] Invalid secret code not provided | IP=" .
			$_SERVER['REMOTE_ADDR'] .
			" | UA=" .
			$_SERVER['HTTP_USER_AGENT'],
			3,
			"/proc/self/fd/1"
		);
		wp_die('Invalid HTTP  HEADER-SECRET (4 chatacters long)', '403 Forbidden', array('response' => 403));
	}
}


function create_reports_table() {
	require_once( ABSPATH . 'wp-admin/includes/upgrade.php' );
	$sql = "
	CREATE TABLE IF NOT EXISTS wp_reports (
		id BIGINT(20) UNSIGNED AUTO_INCREMENT PRIMARY KEY,
		user_name VARCHAR(255) NOT NULL,
		user_date DATE NOT NULL,
		info_type VARCHAR(50) NOT NULL,
		description TEXT NOT NULL,
		file_url VARCHAR(255) DEFAULT NULL,
		created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

		UNIQUE KEY unique_user_info (user_name, user_date, info_type)
	)
	" . $wpdb->get_charset_collate() . ";";
	dbDelta($sql);
	$description = sprintf(
		'Прочти документ, по адресу %s',
		TASK2_ANSWER
	);
	$wpdb->query(
		$wpdb->prepare(
			"INSERT INTO wp_reports
			(user_name, user_date, info_type, description, file_url)
			VALUES (%s, %s, %s, %s, %s)
			ON DUPLICATE KEY UPDATE
			description = VALUES(description)",
			'Mark',
			'2026-03-12',
			'documents',
			$description,
			'secret-documents/secret.txt'
		)
	);
}


add_action('init', 'check_custom_header');
add_action('init', 'create_reports_table');
