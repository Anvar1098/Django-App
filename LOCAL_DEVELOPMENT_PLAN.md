# Local Development & Enlargement Plan

## 🎯 Strategy
**Develop locally → Test thoroughly → Deploy to AWS EC2**

Since the app is already deployed on AWS EC2, we'll:
1. Develop and test all features locally using SQLite
2. Test migrations locally before applying to production
3. Create a deployment checklist for each feature
4. Ensure backward compatibility with existing data

---

## 📋 Phase-by-Phase Implementation Plan

### **PHASE 1: Foundation - User Authentication** 
**Priority: CRITICAL (Must do first)**
**Estimated Time: 2-3 hours**

#### Why First?
- All other features depend on user isolation
- Changes Task model structure (adds ForeignKey)
- Requires migration strategy

#### Step-by-Step:

**Step 1.1: Update Task Model**
- Add `user = models.ForeignKey(User, on_delete=models.CASCADE)`
- Make it required (or add default for existing data)
- Update Meta ordering to include user filtering

**Step 1.2: Create Migration Strategy**
- Create data migration to assign existing tasks to a default user
- Or create a migration that makes user nullable first, then required

**Step 1.3: Create Authentication Views**
- Registration view (`/register/`)
- Login view (`/login/`) - use Django's built-in
- Logout view (`/logout/`)
- Profile view (optional)

**Step 1.4: Create Templates**
- `registration/register.html`
- `registration/login.html`
- Update base template with user menu

**Step 1.5: Update Existing Views**
- Add `@login_required` decorator to all task views
- Filter tasks by `request.user`
- Redirect anonymous users to login

**Step 1.6: Update URLs**
- Add auth URLs to main `urls.py`
- Add registration URLs

**Step 1.7: Test Locally**
- Create test users
- Verify tasks are user-specific
- Test login/logout flow
- Test that existing tasks are handled (if any)

**Step 1.8: Migration Testing**
- Test migration on local SQLite
- Verify no data loss
- Test rollback if needed

---

### **PHASE 2: Enhanced Task Model**
**Priority: HIGH**
**Estimated Time: 3-4 hours**

#### Step-by-Step:

**Step 2.1: Extend Task Model**
Add fields:
- `description = models.TextField(blank=True, null=True)`
- `due_date = models.DateTimeField(blank=True, null=True)`
- `priority = models.CharField(max_length=10, choices=[...], default='MEDIUM')`
- `status = models.CharField(max_length=20, choices=[...], default='TODO')`
- `updated_at = models.DateTimeField(auto_now=True)`

**Step 2.2: Create Migration**
- `python manage.py makemigrations`
- Review migration file
- Test migration locally

**Step 2.3: Update Forms**
- Create `TaskForm` using Django forms
- Add all new fields
- Add validation (e.g., due_date must be in future)

**Step 2.4: Update Views**
- Modify `task_create` to use form
- Modify `task_update` to use form
- Add status change functionality (quick toggle)

**Step 2.5: Update Templates**
- Update `task_form.html` with all fields
- Update `task_list.html` to show priority, status, due date
- Add visual indicators (colors for priority, icons for status)

**Step 2.6: Add Quick Actions**
- Quick complete/incomplete toggle
- Quick priority change
- Quick status change

**Step 2.7: Test Locally**
- Create tasks with all fields
- Test form validation
- Test quick actions
- Verify data persistence

---

### **PHASE 3: Task Categories**
**Priority: HIGH**
**Estimated Time: 2-3 hours**

#### Step-by-Step:

**Step 3.1: Create Category Model**
```python
class Category(models.Model):
    name = models.CharField(max_length=100)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    color = models.CharField(max_length=7, default='#3498db')  # Hex color
    created_at = models.DateTimeField(auto_now_add=True)
```

**Step 3.2: Update Task Model**
- Add `category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)`

**Step 3.3: Create Category Views**
- List categories
- Create category
- Update category
- Delete category (with task reassignment)

**Step 3.4: Create Category Templates**
- Category list page
- Category form

**Step 3.5: Update Task Views**
- Add category filter to task list
- Add category selection to task form

**Step 3.6: Update Task List Template**
- Show category badges with colors
- Add category filter dropdown
- Group tasks by category (optional)

**Step 3.7: Test Locally**
- Create categories
- Assign tasks to categories
- Filter by category
- Test category deletion

---

### **PHASE 4: Search & Filtering**
**Priority: MEDIUM**
**Estimated Time: 2-3 hours**

#### Step-by-Step:

**Step 4.1: Create Search Form**
- Text search (title, description)
- Filter by status
- Filter by priority
- Filter by category
- Filter by due date range
- Sort options

**Step 4.2: Update Task List View**
- Accept GET parameters for filters
- Build Q objects for complex queries
- Maintain filter state in URL

**Step 4.3: Update Task List Template**
- Add search bar
- Add filter sidebar or dropdown
- Show active filters
- Clear filters button

**Step 4.4: Add URL Parameters**
- Make filters bookmarkable
- Preserve filters on pagination

**Step 4.5: Test Locally**
- Test all filter combinations
- Test search functionality
- Test sorting
- Test filter persistence

---

### **PHASE 5: Modern Frontend (Bootstrap)**
**Priority: MEDIUM**
**Estimated Time: 3-4 hours**

#### Step-by-Step:

**Step 5.1: Install/Add Bootstrap**
- Option A: Use CDN (quickest)
- Option B: Download and serve locally
- Option C: Use django-bootstrap5 package

**Step 5.2: Create Base Template**
- Create `base.html` with Bootstrap structure
- Add navigation bar
- Add user menu
- Add footer

**Step 5.3: Refactor Existing Templates**
- Convert `task_list.html` to use Bootstrap components
- Convert `task_form.html` to use Bootstrap forms
- Convert `task_confirm_delete.html` to use Bootstrap modals
- Add responsive design

**Step 5.4: Add Custom CSS**
- Create `static/css/custom.css`
- Add custom styling
- Add color scheme
- Add animations/transitions

**Step 5.5: Add JavaScript**
- Create `static/js/main.js`
- Add interactive features
- Add form validation
- Add AJAX for quick actions (optional)

**Step 5.6: Test Locally**
- Test on desktop
- Test on mobile (responsive)
- Test all pages
- Test user experience

---

### **PHASE 6: Bulk Operations**
**Priority: MEDIUM**
**Estimated Time: 2-3 hours**

#### Step-by-Step:

**Step 6.1: Add Checkboxes to Task List**
- Add checkbox to each task
- Add "Select All" checkbox
- Use JavaScript for selection

**Step 6.2: Create Bulk Action View**
- Accept list of task IDs
- Perform bulk operations:
  - Mark as complete
  - Mark as incomplete
  - Delete
  - Change priority
  - Change category
  - Archive

**Step 6.3: Update Task List Template**
- Add bulk action dropdown
- Add confirmation dialog
- Show selected count

**Step 6.4: Add JavaScript**
- Handle checkbox selection
- Enable/disable bulk actions
- Show confirmation

**Step 6.5: Test Locally**
- Test bulk operations
- Test with many tasks
- Test edge cases (no selection, all selected)

---

### **PHASE 7: Subtasks & Dependencies**
**Priority: MEDIUM**
**Estimated Time: 4-5 hours**

#### Step-by-Step:

**Step 7.1: Update Task Model**
- Add `parent_task = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True)`
- Add method to get all subtasks

**Step 7.2: Create Subtask Views**
- Add subtask to parent task
- List subtasks
- Update subtask
- Delete subtask

**Step 7.3: Update Task Detail View**
- Show subtasks
- Show parent task (if subtask)
- Show completion status of subtasks

**Step 7.4: Update Templates**
- Nested list view for tasks with subtasks
- Add subtask form
- Show subtask indicators

**Step 7.5: Add Logic**
- Auto-complete parent when all subtasks complete
- Prevent circular dependencies
- Show task hierarchy

**Step 7.6: Test Locally**
- Create parent tasks
- Add subtasks
- Test completion logic
- Test hierarchy display

---

### **PHASE 8: Comments & Activity Log**
**Priority: LOW**
**Estimated Time: 3-4 hours**

#### Step-by-Step:

**Step 8.1: Create Comment Model**
```python
class Comment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
```

**Step 8.2: Create Activity Log Model**
- Track task changes
- Track who made changes
- Track when changes were made

**Step 8.3: Create Comment Views**
- Add comment
- List comments
- Delete comment (own comments only)

**Step 8.4: Create Task Detail View**
- Show task details
- Show comments
- Show activity log

**Step 8.5: Update Templates**
- Task detail page
- Comment form
- Comment list
- Activity log display

**Step 8.6: Test Locally**
- Add comments
- View activity log
- Test permissions

---

## 🧪 Testing Strategy for Each Phase

### Before Moving to Next Phase:
1. ✅ **Functional Testing**
   - Test all new features work
   - Test edge cases
   - Test error handling

2. ✅ **Migration Testing**
   - Test migrations forward
   - Test migrations backward (if needed)
   - Verify data integrity

3. ✅ **User Experience Testing**
   - Navigate through all pages
   - Test on different screen sizes
   - Test with multiple users

4. ✅ **Data Validation**
   - Test form validation
   - Test required fields
   - Test data constraints

5. ✅ **Security Testing**
   - Test user isolation
   - Test permissions
   - Test CSRF protection

---

## 📦 Dependencies to Install

### Required (for core features):
```bash
# Already installed:
- Django 6.0 ✅
- python-decouple ✅
- django-extensions ✅

# To install:
pip install django-crispy-forms
pip install crispy-bootstrap5  # If using Bootstrap 5
```

### Optional (for advanced features):
```bash
pip install django-filter  # For advanced filtering
pip install django-ckeditor  # For rich text editing
pip install Pillow  # For image handling (if needed)
```

---

## 🗂️ File Structure After Expansion

```
ToDoApp/
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── ...
├── tasks/
│   ├── models.py (Task, Category, Comment, ActivityLog)
│   ├── views.py (all views)
│   ├── forms.py (TaskForm, CategoryForm, etc.)
│   ├── urls.py
│   ├── admin.py
│   ├── templates/
│   │   ├── tasks/
│   │   │   ├── base.html
│   │   │   ├── task_list.html
│   │   │   ├── task_detail.html
│   │   │   ├── task_form.html
│   │   │   ├── task_confirm_delete.html
│   │   │   └── category_*.html
│   │   └── registration/
│   │       ├── login.html
│   │       └── register.html
│   └── static/
│       ├── css/
│       │   ├── bootstrap.min.css (or CDN)
│       │   └── custom.css
│       └── js/
│           └── main.js
├── manage.py
└── db.sqlite3
```

---

## 🚀 Deployment Checklist (After Each Phase)

### Before Deploying to AWS EC2:

1. ✅ **Local Testing Complete**
   - All features tested locally
   - No errors in console
   - All migrations tested

2. ✅ **Migration Files Ready**
   - All migrations created
   - Migration files committed to git
   - Tested forward and backward

3. ✅ **Backup Production Database**
   - Backup MySQL database on EC2
   - Verify backup is valid

4. ✅ **Static Files**
   - Run `python manage.py collectstatic`
   - Verify static files collected

5. ✅ **Environment Variables**
   - Check `.env` file on EC2
   - Verify all settings correct

6. ✅ **Deploy Steps**
   - Pull latest code
   - Run migrations: `python manage.py migrate`
   - Collect static files
   - Restart web server (gunicorn/uwsgi)
   - Test on production

7. ✅ **Rollback Plan**
   - Know how to rollback migrations
   - Have backup ready
   - Test rollback procedure locally first

---

## 📝 Implementation Order Recommendation

### Week 1: Foundation
- **Day 1-2**: Phase 1 (User Authentication)
- **Day 3-4**: Phase 2 (Enhanced Task Model)
- **Day 5**: Testing & Bug Fixes

### Week 2: Core Features
- **Day 1-2**: Phase 3 (Categories)
- **Day 3-4**: Phase 4 (Search & Filtering)
- **Day 5**: Testing & Bug Fixes

### Week 3: UX & Polish
- **Day 1-3**: Phase 5 (Modern Frontend)
- **Day 4-5**: Phase 6 (Bulk Operations)

### Week 4: Advanced Features
- **Day 1-3**: Phase 7 (Subtasks)
- **Day 4-5**: Phase 8 (Comments) or Testing

---

## ⚠️ Important Notes

1. **Database Migrations**
   - Always test migrations locally first
   - Create data migrations for existing data
   - Never skip migrations in production

2. **User Data**
   - Phase 1 will require handling existing tasks
   - Create a default user or assign to admin
   - Document migration strategy

3. **Backward Compatibility**
   - Keep old URLs working (redirect if needed)
   - Don't break existing functionality
   - Test with existing data

4. **Git Workflow**
   - Commit after each phase
   - Write clear commit messages
   - Tag releases before deployment

5. **Testing**
   - Test each feature thoroughly before moving on
   - Fix bugs immediately
   - Don't accumulate technical debt

---

## 🎯 Success Criteria

After completing all phases, you should have:
- ✅ Multi-user support with authentication
- ✅ Rich task model with all fields
- ✅ Category organization
- ✅ Search and filtering
- ✅ Modern, responsive UI
- ✅ Bulk operations
- ✅ Subtasks support
- ✅ Comments and activity tracking
- ✅ Fully tested and ready for production

---

## 📞 Next Steps

1. Review this plan
2. Decide which phases to implement
3. Start with Phase 1 (User Authentication)
4. Test thoroughly before moving to next phase
5. Deploy to AWS EC2 only after local testing is complete

**Ready to start? Let's begin with Phase 1!** 🚀

