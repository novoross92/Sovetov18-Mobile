from playwright.sync_api import sync_playwright
import json
BASE="http://127.0.0.1:8000"
with sync_playwright() as pw:
    for kind in ("chromium","webkit"):
        browser=getattr(pw,kind).launch()
        ctx=browser.new_context(viewport={"width":390,"height":844})
        page=ctx.new_page()
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.on("dialog",lambda d:d.accept())
        page.goto(BASE+"/client-10.13/")
        assert page.locator("#login").is_disabled()
        assert page.locator("#signIn").is_disabled()
        page.evaluate("navigator.serviceWorker.ready")
        page.wait_for_function("!!navigator.serviceWorker.controller")
        ctx.set_offline(True)
        page.reload(wait_until="load")
        assert page.locator("#signIn").is_disabled()
        page.locator("#manual").click()
        data=page.evaluate("""async()=> {
          const t={schema:'s18-task-v1',id:S18.id(),relay:S18.random(),assignee:'Synthetic test',floor:1,floorName:'Test floor',rooms:[{id:'demo',label:'Demo room',points:[[0,0],[100,0],[100,100],[0,100]],objects:[]}]};
          const pass=S18.random();return {pass,box:await S18.seal('task',S18.task(t),pass)};
        }""")
        page.locator("#tf").set_input_files({"name":"synthetic.s18task","mimeType":"application/json","buffer":json.dumps(data["box"]).encode()})
        page.locator("#pass").fill(data["pass"])
        page.locator("#open").click()
        page.locator("#work").wait_for(state="visible")
        page.locator("#add").click()
        page.locator("#f_name").fill("Synthetic printer")
        page.locator("#type").select_option("printer")
        page.locator("#save").click()
        page.locator("#work").wait_for(state="visible")
        page.locator("#checked").check()
        page.wait_for_function("document.getElementById('progress').textContent.includes('1 из 1')")
        assert not errors,errors
        print("PASS",kind,"offline shell, disabled public login, synthetic encrypted task, edit and check")
        ctx.close()
        browser.close()
