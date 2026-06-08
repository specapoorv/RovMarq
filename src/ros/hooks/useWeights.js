import { useTopic } from './useTopic';
import { TOPICS } from '../topics';

export function useWeights() {
    const { msg, connected } = useTopic(
        TOPICS.WEIGHTS,
        'std_msgs/Float32MultiArray',
        { throttleMs: 100 }
    );

    if (!msg) return { data: null, connected };

    return ({
        connected,
        data: {
            weight1: msg.data[0],
            weight2: msg.data[1],
            weight3: msg.data[2],
        }
    });
}