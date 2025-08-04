<?php
/**
 * Simple PHP API for testing with OWL AI Agent
 * 
 * Usage: php -S localhost:8080 simple_php_api.php
 */

header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS');
header('Access-Control-Allow-Headers: Content-Type, Authorization');

// Handle preflight requests
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

// Simple in-memory data store (for demo purposes)
$users = [
    1 => ['id' => 1, 'name' => 'John Doe', 'email' => 'john@example.com', 'created_at' => '2024-01-01'],
    2 => ['id' => 2, 'name' => 'Jane Smith', 'email' => 'jane@example.com', 'created_at' => '2024-01-02'],
    3 => ['id' => 3, 'name' => 'Bob Johnson', 'email' => 'bob@example.com', 'created_at' => '2024-01-03'],
];

// Parse request
$method = $_SERVER['REQUEST_METHOD'];
$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$segments = explode('/', trim($path, '/'));

// Remove 'api' from segments if present
if (isset($segments[0]) && $segments[0] === 'api') {
    array_shift($segments);
}

$resource = $segments[0] ?? '';
$id = $segments[1] ?? null;
$action = $segments[2] ?? null;

// Get request body
$input = json_decode(file_get_contents('php://input'), true) ?? [];

// Helper function to send JSON response
function sendResponse($data, $status = 200) {
    http_response_code($status);
    echo json_encode($data);
    exit;
}

// Helper function to find user by email
function findUserByEmail($email) {
    global $users;
    foreach ($users as $user) {
        if ($user['email'] === $email) {
            return $user;
        }
    }
    return null;
}

// Helper function to search users
function searchUsers($query) {
    global $users;
    $results = [];
    foreach ($users as $user) {
        if (stripos($user['name'], $query) !== false || 
            stripos($user['email'], $query) !== false) {
            $results[] = $user;
        }
    }
    return $results;
}

// Route handling
try {
    switch ($resource) {
        case 'users':
            switch ($method) {
                case 'GET':
                    if ($id === 'search') {
                        // Search users
                        $query = $_GET['q'] ?? '';
                        $limit = min((int)($_GET['limit'] ?? 10), 100);
                        
                        if (empty($query)) {
                            sendResponse([
                                'success' => false,
                                'error' => 'Search query required'
                            ], 400);
                        }
                        
                        $results = array_slice(searchUsers($query), 0, $limit);
                        sendResponse([
                            'success' => true,
                            'data' => $results,
                            'query' => $query,
                            'count' => count($results)
                        ]);
                    } elseif ($id) {
                        // Get specific user
                        $userId = (int)$id;
                        if (isset($users[$userId])) {
                            sendResponse([
                                'success' => true,
                                'data' => $users[$userId]
                            ]);
                        } else {
                            sendResponse([
                                'success' => false,
                                'error' => 'User not found'
                            ], 404);
                        }
                    } elseif ($action === 'search') {
                        // Search users
                        $query = $_GET['q'] ?? '';
                        $limit = min((int)($_GET['limit'] ?? 10), 100);
                        
                        if (empty($query)) {
                            sendResponse([
                                'success' => false,
                                'error' => 'Search query required'
                            ], 400);
                        }
                        
                        $results = array_slice(searchUsers($query), 0, $limit);
                        sendResponse([
                            'success' => true,
                            'data' => $results,
                            'query' => $query,
                            'count' => count($results)
                        ]);
                    } else {
                        // Get all users
                        sendResponse([
                            'success' => true,
                            'data' => array_values($users),
                            'count' => count($users)
                        ]);
                    }
                    break;
                
                case 'POST':
                    // Create new user
                    if (empty($input['name']) || empty($input['email'])) {
                        sendResponse([
                            'success' => false,
                            'error' => 'Name and email are required'
                        ], 400);
                    }
                    
                    // Check if email already exists
                    if (findUserByEmail($input['email'])) {
                        sendResponse([
                            'success' => false,
                            'error' => 'Email already exists'
                        ], 409);
                    }
                    
                    $newId = max(array_keys($users)) + 1;
                    $newUser = [
                        'id' => $newId,
                        'name' => $input['name'],
                        'email' => $input['email'],
                        'created_at' => date('Y-m-d H:i:s')
                    ];
                    
                    // Add any additional fields
                    foreach ($input as $key => $value) {
                        if (!in_array($key, ['name', 'email'])) {
                            $newUser[$key] = $value;
                        }
                    }
                    
                    $users[$newId] = $newUser;
                    
                    sendResponse([
                        'success' => true,
                        'message' => 'User created successfully',
                        'data' => $newUser
                    ], 201);
                    break;
                
                case 'PUT':
                    // Update user
                    if (!$id) {
                        sendResponse([
                            'success' => false,
                            'error' => 'User ID required'
                        ], 400);
                    }
                    
                    $userId = (int)$id;
                    if (!isset($users[$userId])) {
                        sendResponse([
                            'success' => false,
                            'error' => 'User not found'
                        ], 404);
                    }
                    
                    // Update user data
                    foreach ($input as $key => $value) {
                        if ($key !== 'id') {
                            $users[$userId][$key] = $value;
                        }
                    }
                    $users[$userId]['updated_at'] = date('Y-m-d H:i:s');
                    
                    sendResponse([
                        'success' => true,
                        'message' => 'User updated successfully',
                        'data' => $users[$userId]
                    ]);
                    break;
                
                case 'DELETE':
                    // Delete user
                    if (!$id) {
                        sendResponse([
                            'success' => false,
                            'error' => 'User ID required'
                        ], 400);
                    }
                    
                    $userId = (int)$id;
                    if (!isset($users[$userId])) {
                        sendResponse([
                            'success' => false,
                            'error' => 'User not found'
                        ], 404);
                    }
                    
                    unset($users[$userId]);
                    
                    sendResponse([
                        'success' => true,
                        'message' => 'User deleted successfully'
                    ]);
                    break;
                
                default:
                    sendResponse([
                        'success' => false,
                        'error' => 'Method not allowed'
                    ], 405);
            }
            break;
        
        case 'system':
            if ($id === 'status' || $action === 'status') {
                sendResponse([
                    'success' => true,
                    'data' => [
                        'status' => 'online',
                        'timestamp' => date('Y-m-d H:i:s'),
                        'version' => '1.0.0',
                        'users_count' => count($users),
                        'memory_usage' => memory_get_usage(true),
                        'uptime' => 'N/A (stateless)'
                    ]
                ]);
            } else {
                sendResponse([
                    'success' => false,
                    'error' => 'Invalid system action'
                ], 404);
            }
            break;
        
        case '':
            // Root endpoint
            sendResponse([
                'success' => true,
                'message' => 'Simple PHP API for OWL AI Agent',
                'version' => '1.0.0',
                'endpoints' => [
                    'GET /api/users' => 'Get all users',
                    'GET /api/users/{id}' => 'Get user by ID',
                    'GET /api/users/search?q={query}' => 'Search users',
                    'POST /api/users' => 'Create new user',
                    'PUT /api/users/{id}' => 'Update user',
                    'DELETE /api/users/{id}' => 'Delete user',
                    'GET /api/system/status' => 'Get system status'
                ]
            ]);
            break;
        
        default:
            sendResponse([
                'success' => false,
                'error' => 'Endpoint not found'
            ], 404);
    }
    
} catch (Exception $e) {
    sendResponse([
        'success' => false,
        'error' => 'Internal server error: ' . $e->getMessage()
    ], 500);
}
?>
