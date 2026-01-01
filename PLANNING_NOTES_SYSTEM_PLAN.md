# Planning & Notes System Enhancement Plan

## Overview
Transform the ToDo app into a comprehensive personal planning and note-taking system with rich text notes, project management, drawing capabilities, and file attachments.

---

## Current State Analysis

### What We Have ✅
- Task management (CRUD operations)
- Subtasks (hierarchical structure)
- Categories with color coding
- Comments on tasks
- Task descriptions (plain text)
- Search and filtering
- User profiles

### What We Need ❌
- Rich text editing (formatting, markdown)
- Standalone notes (separate from tasks)
- Project model (containers for tasks)
- Drawing/diagram tools
- File attachments (images, PDFs, documents)
- Note organization (folders, tags, linking)
- Project templates

---

## Phase 1: Rich Text Notes & File Attachments

### 1.1 Rich Text Editor Integration
**Goal**: Replace plain text with rich text editing capabilities

**Features**:
- Text formatting (bold, italic, underline, strikethrough)
- Lists (ordered, unordered, checklists)
- Headings (H1-H6)
- Links
- Code blocks
- Markdown support
- Image embedding

**Technical Implementation**:
- **Option A**: TinyMCE (recommended)
  - Free, open-source
  - Easy Django integration
  - Good documentation
  - File upload support
  
- **Option B**: Quill.js
  - Lightweight
  - Modern interface
  - Good for mobile
  
- **Option C**: Markdown Editor
  - Simple implementation
  - Lightweight
  - Developer-friendly

**Files to Modify**:
- `tasks/models.py`: Add rich text field to Task.description
- `tasks/forms.py`: Replace TextField with RichTextFormField
- `tasks/templates/tasks/task_form.html`: Add editor widget
- `config/settings.py`: Add TinyMCE/Quill configuration

**New Dependencies**:
```python
# For TinyMCE
django-tinymce

# OR for Quill
django-quill-editor

# OR for Markdown
django-markdownx
```

**Database Changes**:
- Task.description: Keep as TextField (stores HTML/Markdown)
- No migration needed if keeping same field type

---

### 1.2 File Attachments
**Goal**: Allow users to attach files to tasks, notes, and projects

**Features**:
- Upload images (JPG, PNG, GIF, WebP)
- Upload documents (PDF, DOC, DOCX, TXT)
- Upload other files (ZIP, etc.)
- File size limits (e.g., 10MB per file)
- Multiple files per task/note
- File preview (images, PDFs)
- File download
- File deletion

**Technical Implementation**:
- Create `Attachment` model
- Use Django's FileField/ImageField
- Configure MEDIA settings
- Add file validation

**New Model**:
```python
class Attachment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, null=True, blank=True)
    note = models.ForeignKey('Note', on_delete=models.CASCADE, null=True, blank=True)
    project = models.ForeignKey('Project', on_delete=models.CASCADE, null=True, blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    file = models.FileField(upload_to='attachments/%Y/%m/%d/')
    file_name = models.CharField(max_length=255)
    file_size = models.IntegerField()
    file_type = models.CharField(max_length=50)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-uploaded_at']
```

**Files to Create/Modify**:
- `tasks/models.py`: Add Attachment model
- `tasks/forms.py`: Add file upload field
- `tasks/views.py`: Handle file uploads
- `tasks/templates/`: Display attachments
- `config/settings.py`: Configure file upload limits

**Dependencies**:
- Pillow (already installed for images)
- python-magic (optional, for file type detection)

---

## Phase 2: Standalone Notes System

### 2.1 Notes Model
**Goal**: Create a separate notes system independent of tasks

**Features**:
- Create standalone notes
- Rich text notes
- Note categories/tags
- Note linking (link notes to tasks/projects)
- Note search
- Note organization (folders/notebooks)

**New Model**:
```python
class Note(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()  # Rich text/HTML
    notebook = models.ForeignKey('Notebook', on_delete=models.SET_NULL, null=True, blank=True)
    tags = models.ManyToManyField('Tag', blank=True)
    is_pinned = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-is_pinned', '-updated_at']

class Notebook(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    color = models.CharField(max_length=7, default='#3498db')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']

class Tag(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    color = models.CharField(max_length=7, default='#95a5a6')
    
    class Meta:
        unique_together = ['user', 'name']
        ordering = ['name']
```

**Features to Implement**:
- CRUD operations for notes
- Notebook management
- Tag system
- Note search
- Note linking to tasks/projects
- Rich text editor for notes

**Files to Create**:
- `tasks/models.py`: Add Note, Notebook, Tag models
- `tasks/forms.py`: NoteForm, NotebookForm
- `tasks/views.py`: Note CRUD views
- `tasks/urls.py`: Note URLs
- `tasks/templates/tasks/note_*.html`: Note templates

**Database Changes**:
- New tables: Note, Notebook, Tag
- Migration required

---

### 2.2 Note-Task Linking
**Goal**: Link notes to tasks and projects

**Implementation**:
- Add ForeignKey from Note to Task (optional)
- Add ForeignKey from Note to Project (optional)
- Display linked notes in task/project detail views
- Allow creating notes from tasks

**Model Changes**:
```python
class Note(models.Model):
    # ... existing fields
    linked_task = models.ForeignKey(Task, on_delete=models.SET_NULL, null=True, blank=True)
    linked_project = models.ForeignKey('Project', on_delete=models.SET_NULL, null=True, blank=True)
```

---

## Phase 3: Project Management System

### 3.1 Project Model
**Goal**: Create projects as containers for tasks, notes, and files

**Features**:
- Projects contain multiple tasks
- Project-level notes/documentation
- Project progress tracking
- Project templates
- Project sharing (future)

**New Model**:
```python
class Project(models.Model):
    STATUS_CHOICES = [
        ('PLANNING', 'Planning'),
        ('ACTIVE', 'Active'),
        ('ON_HOLD', 'On Hold'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)  # Rich text
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PLANNING')
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    color = models.CharField(max_length=7, default='#3498db')
    is_template = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-updated_at']
```

**Task Model Update**:
```python
class Task(models.Model):
    # ... existing fields
    project = models.ForeignKey('Project', on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks')
    # Keep parent_task for subtasks within projects
```

**Features to Implement**:
- Project CRUD operations
- Project dashboard
- Project progress calculation
- Project templates (create project from template)
- Project filtering/grouping
- Project notes section

**Files to Create/Modify**:
- `tasks/models.py`: Add Project model, update Task model
- `tasks/forms.py`: ProjectForm
- `tasks/views.py`: Project views
- `tasks/urls.py`: Project URLs
- `tasks/templates/tasks/project_*.html`: Project templates
- `tasks/templates/tasks/task_list.html`: Add project filter

**Database Changes**:
- New table: Project
- Task table: Add project ForeignKey
- Migration required

---

### 3.2 Project Dashboard
**Goal**: Visual overview of all projects

**Features**:
- List all projects with status
- Project progress bars
- Task counts per project
- Quick actions
- Project filtering

**View to Create**:
- `project_dashboard` view
- Display projects in cards/grid
- Show progress, task counts, status

---

## Phase 4: Drawing & Diagram Tools

### 4.1 Drawing Canvas
**Goal**: Allow users to draw diagrams and sketches

**Features**:
- Drawing canvas (draw with mouse/touch)
- Basic shapes (rectangle, circle, line, arrow)
- Text annotations
- Color picker
- Save drawings as images
- Attach drawings to tasks/notes/projects

**Technical Implementation**:
- **Option A**: Fabric.js (recommended)
  - Powerful canvas library
  - Good for drawing tools
  - Export to image
  
- **Option B**: Excalidraw (open-source)
  - Beautiful hand-drawn style
  - More complex integration
  
- **Option C**: Simple HTML5 Canvas
  - Lightweight
  - Full control
  - More coding required

**New Model**:
```python
class Drawing(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    image = models.ImageField(upload_to='drawings/%Y/%m/%d/')
    task = models.ForeignKey(Task, on_delete=models.SET_NULL, null=True, blank=True)
    note = models.ForeignKey(Note, on_delete=models.SET_NULL, null=True, blank=True)
    project = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
```

**Implementation Steps**:
1. Create drawing canvas template
2. Integrate Fabric.js
3. Add drawing tools (pen, shapes, text)
4. Save drawing as image
5. Store in Drawing model
6. Display in task/note/project views

**Files to Create**:
- `tasks/models.py`: Add Drawing model
- `tasks/views.py`: Drawing views
- `tasks/templates/tasks/drawing_canvas.html`: Drawing interface
- `tasks/static/js/drawing.js`: Drawing functionality
- `tasks/urls.py`: Drawing URLs

**Dependencies**:
- Fabric.js (via CDN or static files)
- No Python dependencies needed

---

### 4.2 Diagram Builder
**Goal**: Create structured diagrams (flowcharts, mind maps)

**Features**:
- Flowchart builder
- Mind map creator
- Simple diagram templates
- Export diagrams as images
- Link diagram elements

**Implementation**:
- Use a diagramming library:
  - **Mermaid.js**: Text-based diagrams (flowcharts, mind maps)
  - **Draw.io**: Full diagram editor (complex)
  - **jsPlumb**: For flowcharts

**Recommendation**: Start with Mermaid.js
- Simple text-based syntax
- Easy to integrate
- Good for flowcharts and mind maps
- Lightweight

**New Field in Note/Project**:
```python
class Note(models.Model):
    # ... existing fields
    diagram_code = models.TextField(blank=True)  # Mermaid code
    diagram_type = models.CharField(max_length=50, blank=True)  # 'flowchart', 'mindmap', etc.
```

**Files to Create/Modify**:
- `tasks/models.py`: Add diagram fields
- `tasks/templates/`: Add Mermaid.js rendering
- `tasks/static/js/`: Diagram editor

**Dependencies**:
- Mermaid.js (via CDN)

---

## Phase 5: Enhanced Organization

### 5.1 Note Organization
**Features**:
- Notebooks (folders for notes)
- Tags for notes
- Note search (full-text)
- Note filters
- Pinned notes
- Archived notes

**Already covered in Phase 2.1**

---

### 5.2 Project Templates
**Goal**: Create reusable project templates

**Features**:
- Save project as template
- Create project from template
- Template library
- Share templates (future)

**Implementation**:
- Add `is_template` field to Project (already in model)
- Create template views
- Template selection when creating project

**Files to Create**:
- `tasks/views.py`: Template views
- `tasks/templates/tasks/project_template_*.html`: Template UI

---

### 5.3 Advanced Search
**Goal**: Search across tasks, notes, projects, files

**Features**:
- Unified search
- Search in content (full-text)
- Filter by type (task/note/project)
- Search in attachments
- Recent searches

**Implementation**:
- Create unified search view
- Search across Task, Note, Project models
- Use Django's Q objects for complex queries
- Add search filters

**Files to Create/Modify**:
- `tasks/views.py`: Unified search view
- `tasks/templates/tasks/search_results.html`: Search results
- `tasks/templates/base.html`: Add search bar

---

## Implementation Phases Summary

### Phase 1: Foundation (Week 1)
- ✅ Rich text editor integration
- ✅ File attachments system
- **Priority**: High
- **Complexity**: Medium

### Phase 2: Notes System (Week 2)
- ✅ Standalone notes model
- ✅ Notebooks and tags
- ✅ Note-task linking
- **Priority**: High
- **Complexity**: Medium

### Phase 3: Projects (Week 2-3)
- ✅ Project model
- ✅ Project dashboard
- ✅ Task-project linking
- **Priority**: High
- **Complexity**: Medium

### Phase 4: Drawing Tools (Week 3-4)
- ✅ Drawing canvas
- ✅ Diagram builder (Mermaid)
- **Priority**: Medium
- **Complexity**: High

### Phase 5: Polish (Week 4)
- ✅ Project templates
- ✅ Advanced search
- ✅ UI improvements
- **Priority**: Low
- **Complexity**: Low-Medium

---

## Technical Requirements

### New Dependencies
```python
# Rich text editor
django-tinymce  # OR django-quill-editor

# File handling (already have Pillow)
python-magic  # Optional, for file type detection

# No additional dependencies for drawing (use CDN libraries)
```

### Database Changes
- New models: Note, Notebook, Tag, Project, Attachment, Drawing
- Task model: Add project ForeignKey
- Multiple migrations required

### Storage Requirements
- Media files: Attachments, drawings, images
- Estimate: ~100MB per active user (with files)
- AWS free tier: 30GB EBS storage (sufficient for many users)

### Performance Considerations
- File uploads: Limit file sizes (10MB default)
- Image optimization: Resize large images
- Pagination: For notes, projects lists
- Caching: Consider caching for frequently accessed data

---

## User Interface Changes

### New Pages/Sections
1. **Notes Section**
   - Notes list page
   - Note detail/edit page
   - Notebooks management
   - Tags management

2. **Projects Section**
   - Projects dashboard
   - Project detail page
   - Project templates

3. **Drawing Section**
   - Drawing canvas page
   - Drawing gallery

4. **Enhanced Task Pages**
   - Rich text in descriptions
   - File attachments display
   - Linked notes section
   - Project association

### Navigation Updates
- Add "Notes" to main navigation
- Add "Projects" to main navigation
- Update task list to show projects
- Add search bar to header

---

## Testing Checklist

### Phase 1 Testing
- [ ] Rich text editor loads correctly
- [ ] Text formatting works
- [ ] File uploads work
- [ ] File preview works
- [ ] File deletion works
- [ ] File size limits enforced

### Phase 2 Testing
- [ ] Notes CRUD operations
- [ ] Notebooks work correctly
- [ ] Tags work correctly
- [ ] Note linking to tasks works
- [ ] Note search works

### Phase 3 Testing
- [ ] Projects CRUD operations
- [ ] Task-project linking works
- [ ] Project progress calculation
- [ ] Project templates work
- [ ] Project dashboard displays correctly

### Phase 4 Testing
- [ ] Drawing canvas works
- [ ] Drawings save correctly
- [ ] Diagrams render correctly
- [ ] Drawing attachments work

---

## Migration Strategy

### Step 1: Backup
- Backup current database
- Backup media files (if any)

### Step 2: Install Dependencies
```bash
pip install django-tinymce  # or chosen editor
pip install python-magic  # optional
```

### Step 3: Create Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 4: Test Locally
- Test all new features
- Verify data integrity
- Check performance

### Step 5: Deploy
- Deploy to AWS EC2
- Run migrations on production
- Test on production

---

## Future Enhancements (Post-Phase 5)

### Possible Additions
1. **Collaboration**
   - Share projects with other users
   - Collaborative notes
   - Comments on projects

2. **Export/Import**
   - Export projects as PDF
   - Export notes as Markdown
   - Import from other tools

3. **Mobile App**
   - React Native app
   - Sync with web app

4. **AI Features** (if resources allow)
   - Smart categorization
   - Task suggestions
   - Note summarization

---

## Estimated Timeline

- **Phase 1**: 3-5 days
- **Phase 2**: 4-6 days
- **Phase 3**: 4-6 days
- **Phase 4**: 5-7 days
- **Phase 5**: 2-3 days

**Total**: ~3-4 weeks of development

---

## Success Metrics

### Functionality
- ✅ Users can create rich text notes
- ✅ Users can attach files to tasks/notes
- ✅ Users can organize work in projects
- ✅ Users can draw diagrams
- ✅ All features work on AWS free tier

### User Experience
- ✅ Intuitive interface
- ✅ Fast performance
- ✅ Mobile-responsive
- ✅ Easy to use

---

## Notes

- All features should work within AWS free tier constraints
- Prioritize lightweight solutions
- Test thoroughly before deployment
- Keep user experience simple and intuitive
- Maintain backward compatibility with existing tasks

---

## Approval Checklist

Before starting implementation, confirm:
- [ ] Phase priorities (which phases to do first)
- [ ] Rich text editor choice (TinyMCE/Quill/Markdown)
- [ ] Drawing library choice (Fabric.js/Mermaid)
- [ ] File size limits
- [ ] Feature priorities (which features are must-have vs nice-to-have)

---

**Document Version**: 1.0  
**Created**: 2026-01-XX  
**Last Updated**: 2026-01-XX

