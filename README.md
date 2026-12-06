# PrintPaint Studio
## 3D Printing and Miniature Painting Order Management

A Django web application for requesting 3D printing, miniature painting, or both.

Django · Python · PostgreSQL · Django Templates · Pillow

</div>About the Project
PrintPaint Studio is an individual Django Advanced project. Visitors can browse the public gallery. Customers can prepare orders and upload models or reference images before submitting them to the studio. Studio staff can review the order queue and manage their own paint inventory.

---

# Features
* A public homepage and gallery with before and after images for published, completed work with recorded customer consent.
* Registration, login, POST logout, and profile editing using a custom user model.
* Draft order CRUD, with confirmation before deletion or submission. Submitted orders stay visible in the customer's order history.
* Private downloads for STL files and reference images, scoped by order ownership or studio permissions.
* Paint and paint-scheme CRUD for studio staff, with inventory scoped to its creator.
* Order search, status filtering, sorting, and pagination. Staff can also search and sort their paint inventory.
* A private inbox and a management command for delivering queued notifications.
* Class-based views, reusable mixins, model and form validation, and a custom 404 template.

---
  
Project Structure

```
|Directory |Purpose
| --- | --- |
| `accounts/` |Custom users, authentication, profiles, and group permissions |
| `common/` |Homepage, shared mixins, and template tags |
| `orders/` |Customer drafts, submission, private uploads, and studio queue |
| `painting/` |Paints, schemes, and color proposal models |
| `printing/` |Print methods and materials |
| `production/` |Production step models |
| `portfolio/` |Public gallery and showcase publication |
| `notifications/` |Inbox and notification worker |
| `printPaintStudio/` |Project settings and root URL configuration |
| `templates/` and `static/` |Page templates and static assets |
```

# Getting Started
   Run the following commands in the directory containing manage.py. Use Python 3.12 or later and a running PostgreSQL instance.

   Clone the repository

```
   git clone https://github.com/dramppet/printPaintStudio.git
```
1. Create virtual environment

Windows PowerShell

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS or Linux

```
python3 -m venv .venv
source .venv/bin/activate
```
2. Install dependencies

```
pip install -r requirements.txt
```

---

3.Environment Variables

Create a `.env` file in the root directory.

Example:

```
DB_NAME=db_base_name
DB_USER=your_user
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=port



4. Apply migrations and start Django
```
python manage.py check
python manage.py migrate
python manage.py runserver
```
Open http://127.0.0.1:8000/.

# First-Time Usage

Customer
1. Register and sign in. Registration assigns the account to the Customers group.
2. Open My Orders and create a draft. For an initial painting-only order, upload a reference image of the printed figure.
3. For an order that includes printing, upload an STL file, enter the target height in millimetres, and select an available print material. On an empty database an available material must be added before submitting a print order.
4. Open the draft, review the details, and confirm submission. Drafts can also be edited or deleted before submission.

Studio staff
1. Run python manage.py createsuperuser and sign in to Django Admin.
2. Assign a user to StudioStaff. The project creates the groups and sets up the studio permissions after migrations.
3. Sign in as that user and open the studio queue at /orders/studio/. Open a submitted order to review its details and download its available files.
4. Use /studio/paints/ and /studio/schemes/ to manage the user's inventory. Public paint schemes are available on the customer order form.

# Public Pages

```
|Method	|URL	|Django name	|Purpose|
| --- | --- |--- | --- |
|GET	|/	|home	|Homepage
|GET	|/gallery/	|portfolio:list	|Published showcases, 12 per page
|GET	|/gallery/{id}/	|portfolio:detail	|Showcase details
|GET	|/gallery/{id}/{kind}/	|portfolio:image	|Before or after image. Use before or after for {kind}
```

Gallery entries require a completed order, a publication timestamp, and recorded consent.

# Accounts and Inbox

```
|Method	|URL	|Django name	|Purpose
| --- | --- | --- | --- |
|GET /POST	|/accounts/register/ |accounts:register |Open the registration form or create a customer account|
|GET / POST	|/accounts/login/	|accounts:login	|Open the login form or sign in
|POST	|/accounts/logout/	|accounts:logout	|Sign out
|GET / POST	|/accounts/profile/	|accounts:profile	|View or update the signed-in user's profile
|GET	|/inbox/	|inbox	|Delivered notifications addressed to the signed-in user, 20 per page
|GET / POST	|/admin/ and subpaths	|admin:index at the root	|Django administration for authorized admin users


# Customer Orders

Sign in to access these pages. Orders and attachments are scoped to the signed-in customer. Edit, delete, and submit actions require a draft.

```
|Method	|URL	|Django name	|Purpose
| --- | --- | --- | --- |
|GET	|/orders/	|orders:list	|Browse, search, filter, and sort your orders
|GET / POST	|/orders/new/	|orders:create	|Open the order form or create a draft
|GET	|/orders/{id}/	|orders:detail	|View your order details
|GET / POST	|/orders/{id}/edit/	|orders:update	|Open the edit form or save changes to a draft
|GET / POST	|/orders/{id}/delete/	|orders:delete	|Open the confirmation page or delete a draft
|GET / POST	|/orders/{id}/submit/	|orders:submit	|Open the confirmation page or submit a draft
|GET	|/orders/{id}/files/{kind}/	|orders:download	|Download an attachment. Use model for the STL or reference for the image
```

```
|Parameter	|Accepted values
| --- | --- |
|q	|Case-insensitive search by order title
|status	|DRAFT, SUBMITTED, IN_PRODUCTION, COMPLETED, CANCELLED
|sort	|oldest or title. Omit for the model's default ordering
|page	|Page number, with 12 orders per page
```
Example request /orders/?q=dragon&status=DRAFT&sort=oldest&page=1.

# Studio Queue

The queue shows orders that have left draft status. These routes require StudioStaff membership and the orders.view_order permission.

```
|Method	|URL	|Django name	|Purpose
| --- | --- | --- | --- |
|GET	|/orders/studio/	|orders:studio_queue|	Browse the queue, 20 per page
|GET	|/orders/studio/{id}/	|orders:studio_detail|	Review order details
|GET	|/orders/studio/{id}/files/{kind}/	|orders:studio_download|	Download an available model or reference file
```

# Paint Inventory
Inventory pages require StudioStaff membership and the matching model permission. Each user manages the records they created.

```
|Method	|Paint URL	|Paint scheme URL	|Action
| --- | --- | --- | ---|
|GET	|/studio/paints/	|/studio/schemes/	|List
|GET / POST	|/studio/paints/new/	|/studio/schemes/new/	|Create
|GET	|/studio/paints/{id}/	|/studio/schemes/{id}/	|Detail
|GET / POST	|/studio/paints/{id}/edit/	|/studio/schemes/{id}/edit/	|Update
|GET / POST	|/studio/paints/{id}/delete/	|/studio/schemes/{id}/delete/	|Confirm and delete
```


The Django names use the pattern painting:<resource>_<action>. Resources are paints and schemes. Actions are list, create, detail, update, and delete.

Both lists accept q for a case-insensitive name search and sort=reverse for descending name order. Example request /studio/paints/?q=blue&sort=reverse.

# Custom 404 Page
Django renders the project's 404.html template for missing pages when DEBUG=False. To verify it with local HTTP, allow 127.0.0.1 in ALLOWED_HOSTS and temporarily disable SECURE_SSL_REDIRECT, then request /page-that-does-not-exist/.

The route table reflects the URL configuration and views in the supplied PrintPaint Studio archive.
