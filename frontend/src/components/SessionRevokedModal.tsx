import { useNavigate } from 'react-router-dom';
import { Button, Modal, ModalContent, ModalHeader, ModalBody, ModalFooter } from '@heroui/react';

/**
 * Shown when the heartbeat detects this session was revoked (e.g. the account
 * signed in elsewhere). Sends the user back to the login screen.
 */
export default function SessionRevokedModal() {
  const navigate = useNavigate();
  return (
    <Modal isOpen hideCloseButton isDismissable={false}>
      <ModalContent>
        <ModalHeader>Session ended</ModalHeader>
        <ModalBody>
          <p className="text-sm text-slate-600">
            Your session was closed because this account signed in from another device.
          </p>
        </ModalBody>
        <ModalFooter>
          <Button color="primary" radius="sm" onPress={() => navigate('/login')}>
            Sign in again
          </Button>
        </ModalFooter>
      </ModalContent>
    </Modal>
  );
}
