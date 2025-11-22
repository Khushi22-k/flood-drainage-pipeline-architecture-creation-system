# Integrate Whole Website with Correct Workflow

## Information Gathered
- **app.py**: Flask app with routes for prediction, pipeline generation, and fetching reports. Missing submit report route. Root serves flood_prediction.html instead of landing page. Database initialization not called.
- **Frontend Pages**: floodwatch.html (landing), flood_prediction.html (prediction form), dashboard.html (dashboard with reports), pipeline-design.html (pipeline design), report_flood.html (report form), map.html (map view).
- **Database**: db_new.py has functions to initialize DB, insert reports, fetch reports using MySQL.
- **Workflow**: Landing page -> Prediction, Map, or Dashboard. Prediction form calls /predict. Pipeline design calls /generate-pipeline. Report form calls /submit-report (missing). Dashboard fetches /api/reports. Map has static data.

## Plan
1. **Update app.py**:
   - Change root route to serve floodwatch.html as landing page.
   - Add /submit-report route to handle flood report submission with file upload.
   - Initialize database on app startup.

2. **Update Frontend Navigation**:
   - Ensure consistent navigation links across pages.
   - Fix any broken links (e.g., map.html links to index.html which doesn't exist).

3. **Test Integration**:
   - Run the app and verify all routes work.
   - Check database connection and report submission.
   - Ensure workflow flows correctly between pages.

## Dependent Files to Edit
- `app.py`: Add submit route, initialize DB, change root route.
- `frontend/map.html`: Update link from index.html to floodwatch.html.
- Other frontend pages: Check and fix navigation links if needed.

## Followup Steps
- Run the Flask app and test all functionalities.
- Verify database tables are created and reports can be submitted/fetched.
- Test navigation between pages.
- Ensure API calls work correctly (prediction, pipeline, reports).
