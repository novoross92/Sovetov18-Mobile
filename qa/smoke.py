from playwright.sync_api import sync_playwright, expect
import json
import os
BASE="http://127.0.0.1:8000"
with sync_playwright() as pw:
    for kind in (os.environ["S18_BROWSER"],) if os.getenv("S18_BROWSER") else ("chromium","webkit"):
        browser=getattr(pw,kind).launch()
        case=os.getenv("S18_CASE", "all")
        if case in ("all","legacy"):
            ctx=browser.new_context(viewport={"width":390,"height":844})
            page=ctx.new_page()
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.on("dialog",lambda d:d.accept())
            page.goto(BASE+"/client-10.13/")
            assert page.locator("#login").is_disabled()
            assert page.locator("#signIn").is_disabled()
            page.evaluate("navigator.serviceWorker.ready")
            page.wait_for_function("() => !!navigator.serviceWorker.controller")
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
            expect(page.locator("#progress")).to_contain_text("1 из 1", timeout=15000)
            assert not errors,errors
            print("PASS",kind,"offline shell, disabled public login, synthetic encrypted task, edit and check")
            ctx.close()
        if case in ("all","modern"):
            ctx=browser.new_context(viewport={"width":390,"height":844})
            page=ctx.new_page()
            errors=[]
            page.on("pageerror",lambda e: errors.append(str(e)))
            page.on("dialog",lambda d:d.accept())
            page.goto(BASE+"/client-10.15/?v=10.16")
            expect(page.locator("#enter")).to_be_enabled(timeout=15000)
            page.locator("#login").fill("synthetic")
            page.locator("#pass").fill("short")
            page.locator("#enter").click()
            expect(page.locator("#msg")).to_contain_text("пароль")
            page.locator("#pass").fill("Synthetic-Test-Password-123")
            page.locator("#enter").click()
            expect(page.locator("#work")).to_be_visible(timeout=15000)
            page.locator("#reg").set_input_files({"name":"test.mobileconfig","mimeType":"application/xml","buffer":b"<plist/>"})
            page.locator("#load").click()
            expect(page.locator("#msg")).to_contain_text("mobileconfig")
            data=page.evaluate("""async()=>{const login='synthetic';const r={schema:'s18-registry-v1',login,revision:'synthetic-rev',issuedAt:'2026-01-01T00:00:00Z',rights:['add','edit'],plans:[{floor:3,name:'Test floor',w:100,h:100}],rooms:[{id:'room',label:'1',floor:3,points:[[0,0],[100,0],[100,100],[0,100]]}],objects:[]};return {login,box:await S18.seal('registry',r,'Synthetic-Test-Password-123')}}""")
            page.locator("#reg").set_input_files({"name":"synthetic.s18registry","mimeType":"application/octet-stream","buffer":json.dumps(data).encode()})
            page.locator("#load").click()
            expect(page.locator("#rev")).to_contain_text("synthetic-re",timeout=15000)
            page.locator("#exit").click()
            page.locator("#pass").fill("Synthetic-Test-Password-123")
            page.locator("#enter").click()
            expect(page.locator("#work")).to_be_visible(timeout=15000)
            page.evaluate("navigator.serviceWorker.ready")
            page.wait_for_function("() => !!navigator.serviceWorker.controller")
            ctx.set_offline(True)
            page.reload(wait_until="load")
            page.locator("#login").fill("synthetic")
            page.locator("#pass").fill("Synthetic-Test-Password-123")
            page.locator("#enter").click()
            expect(page.locator("#rev")).to_contain_text("synthetic-re",timeout=15000)
            assert not errors,errors
            print("PASS",kind,"10.16 login, wrong file, encrypted registry, re-login and offline restart")
            ctx.close()
        browser.close()
