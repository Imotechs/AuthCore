from django.http import HttpResponse


def index(request):
    """Render the API index page listing all available endpoints."""
    html = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AuthCore — API Index</title>
<style>
  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 800px; margin: 40px auto; padding: 0 20px; background: #f5f5f5; color: #333; }
  h1 { border-bottom: 2px solid #333; padding-bottom: 10px; }
  h2 { color: #555; margin-top: 30px; }
  table { width: 100%; border-collapse: collapse; background: #fff; box-shadow: 0 1px 3px rgba(0,0,0,.1); border-radius: 4px; overflow: hidden; }
  th, td { padding: 10px 14px; text-align: left; border-bottom: 1px solid #eee; font-size: 14px; }
  th { background: #333; color: #fff; font-weight: 600; }
  tr:hover { background: #f0f0f0; }
  code { background: #e8e8e8; padding: 2px 6px; border-radius: 3px; font-size: 13px; }
  .method { display: inline-block; padding: 2px 8px; border-radius: 3px; color: #fff; font-weight: 600; font-size: 12px; }
  .get { background: #61affe; }
  .post { background: #49cc90; }
  .patch { background: #fca130; }
  .delete { background: #f93e3e; }
  .put { background: #fca130; }
  .desc { color: #666; font-size: 13px; }
</style>
</head>
<body>
<h1>AuthCore</h1>
<p class="desc">Custom Authentication & Authorization System</p>

<h2>Authentication</h2>
<table>
  <tr><th>Method</th><th>Endpoint</th><th>Auth</th><th>Description</th></tr>
  <tr><td><span class="method post">POST</span></td><td><code>/api/auth/register/</code></td><td>No</td><td>Register a new user</td></tr>
  <tr><td><span class="method post">POST</span></td><td><code>/api/auth/login/</code></td><td>No</td><td>Login, returns JWT access + refresh tokens</td></tr>
  <tr><td><span class="method post">POST</span></td><td><code>/api/auth/logout/</code></td><td>Yes</td><td>Blacklist refresh token</td></tr>
  <tr><td><span class="method post">POST</span></td><td><code>/api/auth/refresh/</code></td><td>No*</td><td>Refresh access token (requires valid refresh token)</td></tr>
  <tr><td><span class="method get">GET</span></td><td><code>/api/auth/profile/</code></td><td>Yes</td><td>Get current user profile</td></tr>
  <tr><td><span class="method patch">PATCH</span></td><td><code>/api/auth/profile/</code></td><td>Yes</td><td>Update profile fields</td></tr>
  <tr><td><span class="method delete">DELETE</span></td><td><code>/api/auth/profile/</code></td><td>Yes</td><td>Soft-delete account</td></tr>
</table>

<h2>Admin (RBAC Management)</h2>
<table>
  <tr><th>Method</th><th>Endpoint</th><th>Auth</th><th>Description</th></tr>
  <tr><td><span class="method get">GET</span></td><td><code>/api/admin/resources/</code></td><td>Admin</td><td>List resources</td></tr>
  <tr><td><span class="method post">POST</span></td><td><code>/api/admin/resources/</code></td><td>Admin</td><td>Create resource</td></tr>
  <tr><td><span class="method get">GET</span></td><td><code>/api/admin/resources/{id}/</code></td><td>Admin</td><td>Get resource</td></tr>
  <tr><td><span class="method put">PUT</span></td><td><code>/api/admin/resources/{id}/</code></td><td>Admin</td><td>Update resource</td></tr>
  <tr><td><span class="method patch">PATCH</span></td><td><code>/api/admin/resources/{id}/</code></td><td>Admin</td><td>Partial update resource</td></tr>
  <tr><td><span class="method delete">DELETE</span></td><td><code>/api/admin/resources/{id}/</code></td><td>Admin</td><td>Delete resource</td></tr>
  <tr><td colspan="4" style="text-align:center;color:#999;font-style:italic">Same CRUD pattern for <code>/api/admin/actions/</code>, <code>/api/admin/roles/</code>, <code>/api/admin/permissions/</code>, <code>/api/admin/user-roles/</code></td></tr>
</table>

<h2>Mock Business Objects</h2>
<table>
  <tr><th>Method</th><th>Endpoint</th><th>Auth</th><th>Permission Required</th><th>Description</th></tr>
  <tr><td><span class="method get">GET</span></td><td><code>/api/mock/products/</code></td><td>Yes</td><td>product:read</td><td>List mock products</td></tr>
  <tr><td><span class="method get">GET</span></td><td><code>/api/mock/orders/</code></td><td>Yes</td><td>order:read</td><td>List mock orders</td></tr>
  <tr><td><span class="method get">GET</span></td><td><code>/api/mock/documents/</code></td><td>Yes</td><td>document:read</td><td>List mock documents</td></tr>
  <tr><td><span class="method get">GET</span></td><td><code>/api/mock/reports/</code></td><td>Yes</td><td>report:read</td><td>List mock reports</td></tr>
</table>

<h2>Test Accounts</h2>
<table>
  <tr><th>Email</th><th>Password</th><th>Role</th></tr>
  <tr><td>admin@test.com</td><td>Admin123!</td><td>Full access (admin panel + all data)</td></tr>
  <tr><td>manager@test.com</td><td>Manager123!</td><td>Can manage products, orders, documents</td></tr>
  <tr><td>editor@test.com</td><td>Editor123!</td><td>Can create/edit products, documents</td></tr>
  <tr><td>viewer@test.com</td><td>Viewer123!</td><td>Read-only access to products</td></tr>
</table>

<h2>Error Codes</h2>
<table>
  <tr><th>Code</th><th>Meaning</th></tr>
  <tr><td>401</td><td>Missing or invalid authentication token</td></tr>
  <tr><td>403</td><td>Authenticated but insufficient permissions</td></tr>
</table>
</body>
</html>
"""
    return HttpResponse(html)
