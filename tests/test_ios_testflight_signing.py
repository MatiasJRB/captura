"""Guard the split between device-free archiving and authenticated distribution."""
from pathlib import Path
import unittest

WORKFLOW = Path(__file__).resolve().parents[1] / '.github/workflows/ios-testflight.yml'


def step(name):
    text = WORKFLOW.read_text()
    block = text.split('      - name: ' + name + '\n', 1)[1]
    return block.split('      - name: ', 1)[0]


class TestFlightSigningTests(unittest.TestCase):
    def test_archive_does_not_require_a_development_device(self):
        archive = step('Archive')
        self.assertIn('CODE_SIGNING_ALLOWED=NO', archive)
        self.assertNotIn('-allowProvisioningUpdates', archive)
        self.assertNotIn('-authenticationKeyPath', archive)
        self.assertNotIn('-allowProvisioningDeviceRegistration', archive)

    def test_export_keeps_authenticated_app_store_signing(self):
        export = step('Export and upload to TestFlight')
        self.assertIn('-allowProvisioningUpdates', export)
        self.assertIn('-authenticationKeyPath', export)
        self.assertNotIn('CODE_SIGNING_ALLOWED=NO', export)
        self.assertIn('<key>method</key><string>app-store-connect</string>', step('Write the export options'))

    def test_unsigned_archive_is_not_the_distributed_artifact(self):
        workflow = WORKFLOW.read_text()
        self.assertNotIn('uses: actions/upload-artifact', workflow)
        self.assertIn('-exportArchive', step('Export and upload to TestFlight'))
        self.assertIn('if: always()', step('Remove the API key'))


if __name__ == '__main__':
    unittest.main()
