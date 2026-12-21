"""Exercise T12 with generated local sources and explicit synthetic rights decisions."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from pipeline import export_video_contract as exporter
from pipeline.video_contract_v1 import validate as contract


class PortableExportTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.episode = self.root/"episode"
        self.episode.mkdir()
        self.script_path = self.root/"script.json"
        self.decisions_path = self.root/"decisions.json"
        self.refs = [{"id":"claim:1","revision":1}]
        self.script = dict(schema_version="1.0.0",episode_id="synthetic",revision=1,language="es-MX",synthetic=True,
                           kind="script",claims=[dict(id="claim:1",revision=1,text="Dos estaciones ficticias",
                               evidence_id="evidence:1",evidence_revision=1,source="synthetic",
                               limitations=["Ficticio"],status="verified",allowed_use="editorial")],
                           scenes=[dict(id="scene:1",narration="Dos estaciones ficticias",anchor="Dos estaciones",
                               intention="cifra",visual_purpose="Visual",times={"estimated":[1,4]},claims=self.refs,
                               cues=[dict(id="cue:1",role="evidence",required=True,purpose="Evidencia",
                                          claims=self.refs,alternative_cue_id=None)])],
                           budget=dict(mode="offline",max_api_calls=0,max_attempts=1,currency="MXN",
                                       cost_actual=0,cost_limit=0,stop_rule="Sin pago"))
        self.source = "https://example.org/synthetic-fixture"
        self.row = dict(file="exact.png",provider="commons",license="CC0",license_valid=True,asset_type="image",
                        source_url=self.source,media_provenance={"relation":"exact","source_asset_id":"synthetic:1"})
        self.credit = {**self.row,"creator":"Fictitious test creator"}
        self.timeline = [dict(cue_id="old:1",start_seconds=1,end_seconds=4,
                              section={"section_key":"opening","evidence_ids":["evidence:1"]},
                              director={"visual_role":"evidence"},media={"file":"exact.png"})]
        Image.new("RGB",(1280,720),"white").save(self.episode/"exact.png")
        self.write(self.script_path,self.script)
        self.review = dict(script_sha256=contract.file_hash(self.script_path),episode_id="synthetic",revision=1,
                           bindings=[dict(cue_id="cue:1",library_cue_id="old:1")],
                           decisions=[dict(cue_id="cue:1",sha256=contract.file_hash(self.episode/"exact.png"),
                                           permission="licensed",audio_use="not_applicable",source=self.source,
                                           license="CC0",creator=self.credit["creator"],documentary_confirmed=True,
                                           review_ref="synthetic-test-only")])
        self.inputs()

    def write(self,p,data):
        p.write_bytes(exporter.json_bytes(data))

    def inputs(self):
        self.write(self.episode/"edit_manifest.json",dict(timing={"basis":"estimated"},timeline=self.timeline))
        self.write(self.episode/"manifest.json",[self.row])
        self.write(self.episode/"credits.json",{"entries":[self.credit]})
        self.write(self.decisions_path,self.review)

    def run_export(self,name="package",reviews=True):
        out=self.root/name
        result=exporter.export(self.episode,self.script_path,out,
                               decision_path=self.decisions_path if reviews else None)
        return out,result

    def validate(self,out,edit=True):
        script,digest=contract.load(out/"script.json")
        media,_=contract.load(out/"media.json")
        return contract.validate_pair(script,media,digest,root=out,edit=edit)

    def test_portable_and_deterministic(self):
        before={f.name:contract.file_hash(f) for f in self.episode.iterdir()}
        out,result=self.run_export()
        self.assertFalse(result["publication_authorized"])
        self.assertEqual(result["validation"]["ready_assets"],1)
        again,_=self.run_export("again")
        self.assertEqual({p.relative_to(out):p.read_bytes() for p in out.rglob("*") if p.is_file()},
                         {p.relative_to(again):p.read_bytes() for p in again.rglob("*") if p.is_file()})
        moved=self.root/"moved"
        shutil.move(out,moved)
        self.assertEqual(self.validate(moved)["unresolved_required"],[])
        self.assertEqual(before,{f.name:contract.file_hash(f) for f in self.episode.iterdir()})

    def test_no_decision_no_copy(self):
        # retain direct ID mapping but remove the rights decision
        self.review["decisions"]=[]
        self.inputs()
        out,result=self.run_export()
        self.assertIn("local_edit_decision_missing",result["cues"][0]["problems"])
        self.assertFalse((out/"assets").exists())
        self.validate(out,False)
        with self.assertRaises(contract.ContractError):
            self.validate(out)

    def test_stale_hash_and_permissions(self):
        Image.new("RGB",(1280,720),"black").save(self.episode/"exact.png")
        out,result=self.run_export()
        self.assertIn("stale_local_edit_decision",result["cues"][0]["problems"])
        self.assertFalse((out/"assets").exists())
        self.review["decisions"][0]["sha256"]=contract.file_hash(self.episode/"exact.png")
        self.review["decisions"][0]["permission"]="denied"
        self.inputs()
        out,result=self.run_export("denied")
        self.assertIn("permission_not_cleared",result["cues"][0]["problems"])
        self.assertFalse((out/"assets").exists())

    def test_bad_license(self):
        self.row["license"]=self.credit["license"]="unknown"
        self.review["decisions"][0]["license"]="unknown"
        self.inputs()
        out,result=self.run_export()
        self.assertIn("unknown_or_incompatible_license",result["cues"][0]["problems"])
        self.assertFalse((out/"assets").exists())

    def test_escape_and_broken(self):
        self.row["file"]=self.credit["file"]=self.timeline[0]["media"]["file"]="../outside.png"
        shutil.copyfile(self.episode/"exact.png",self.root/"outside.png")
        self.inputs()
        out,result=self.run_export()
        self.assertIn("unsafe_or_missing_path",result["cues"][0]["problems"])
        self.assertFalse((out/"assets").exists())

    def test_wrong_ev_and_timing(self):
        self.timeline[0]["section"]["evidence_ids"]=["wrong"]
        self.timeline[0]["end_seconds"]=5
        self.inputs()
        out,result=self.run_export()
        self.assertIn("evidence_binding_mismatch",result["cues"][0]["problems"])
        self.assertIn("estimated_interval_mismatch",result["cues"][0]["problems"])
        self.assertFalse((out/"assets").exists())

    def test_stale_script(self):
        self.script["revision"]=2
        self.write(self.script_path,self.script)
        with self.assertRaisesRegex(ValueError,"stale decision"):
            self.run_export()

    def test_corrupt_export(self):
        out,_=self.run_export()
        asset=next((out/"assets").iterdir())
        asset.write_bytes(b"modified")
        with self.assertRaisesRegex(contract.ContractError,"hash mismatch"):
            self.validate(out)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_video_offset_and_audio_policy(self):
        target=self.episode/"exact.mp4"
        subprocess.run(["ffmpeg","-v","error","-f","lavfi","-i","color=c=black:s=1280x720:r=10:d=4",
                        "-f","lavfi","-i","sine=frequency=440:duration=4","-c:v","libx264","-preset","ultrafast",
                        "-c:a","aac",str(target)], check=True)
        self.row.update(file=target.name, asset_type="video", original_offset_seconds=1)
        self.credit.update(file=target.name,asset_type="video",original_offset_seconds=1)
        self.timeline[0]["media"].update(file=target.name,original_offset_seconds=1)
        self.review["decisions"][0].update(sha256=contract.file_hash(target), audio_use="mute")
        self.inputs()
        out,result=self.run_export()
        self.assertEqual(result["validation"]["ready_assets"],1)
        asset=contract.load(out/"media.json")[0]["assets"][0]
        self.assertEqual(asset["source_offset_s"],1)
        self.assertEqual(asset["audio_use"],"mute")
        self.assertAlmostEqual(asset["duration_s"],4,places=1)
        self.review["decisions"][0]["audio_use"]="not_applicable"
        self.inputs()
        out,result=self.run_export("noaudio")
        self.assertIn("audio_policy_missing_or_inconsistent",result["cues"][0]["problems"])
        self.assertFalse((out/"assets").exists())

    def test_pin_and_no_overwrite(self):
        exporter.pin()
        self.run_export()
        with self.assertRaisesRegex(ValueError,"fresh directory"):
            self.run_export()
        with self.assertRaisesRegex(ValueError,"fresh directory"):
            exporter.export(self.episode,self.script_path,self.episode/"export")

    def test_binding_to_unknown_and_duplicate(self):
        self.review["bindings"].append(dict(cue_id="other",library_cue_id="old:1"))
        self.inputs()
        with self.assertRaisesRegex(ValueError,"duplicate binding"):
            self.run_export()


if __name__=="__main__":
    unittest.main()
